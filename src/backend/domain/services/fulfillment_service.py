"""
Fulfillment service for order fulfillment workflow.
"""
from datetime import datetime, timezone
from typing import Optional, List
from sqlalchemy.orm import Session, joinedload

from domain.models.fulfillment import FulfillmentTask
from domain.models.order import Order
from domain.models.user import User
from domain.exceptions import NotFoundError, BusinessRuleError


class FulfillmentService:
    """Service for fulfillment operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def start_fulfillment(
        self,
        order_id: int,
        user_id: int
    ) -> FulfillmentTask:
        """Mark order as working and assign to user."""
        order = self.db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise NotFoundError("Order", order_id)
        
        # Create or update fulfillment task
        task = self.db.query(FulfillmentTask).filter(
            FulfillmentTask.order_id == order_id
        ).first()
        
        if not task:
            task = FulfillmentTask(
                store_id=order.store_id,
                order_id=order_id,
                status="preparing"
            )
            self.db.add(task)
        
        task.assigned_to_user_id = user_id
        task.started_at = datetime.now(timezone.utc)
        order.status = "Preparing"
        
        self.db.commit()
        self.db.refresh(task)
        return task
    
    def get_fulfillment_task(self, order_id: int) -> FulfillmentTask:
        """Get fulfillment task for an order (with assigned_user loaded for display name)."""
        task = (
            self.db.query(FulfillmentTask)
            .options(joinedload(FulfillmentTask.assigned_user))
            .filter(FulfillmentTask.order_id == order_id)
            .first()
        )
        if not task:
            raise NotFoundError("FulfillmentTask", order_id)
        return task
    
    def list_fulfillment_tasks(
        self,
        store_id: Optional[int] = None,
        status: Optional[str] = None,
        assigned_to_user_id: Optional[int] = None
    ) -> list[FulfillmentTask]:
        """List fulfillment tasks with filters (assigned_user loaded for display name)."""
        query = (
            self.db.query(FulfillmentTask)
            .options(joinedload(FulfillmentTask.assigned_user))
        )
        if store_id:
            query = query.filter(FulfillmentTask.store_id == store_id)
        if status:
            query = query.filter(FulfillmentTask.status == status)
        if assigned_to_user_id:
            query = query.filter(FulfillmentTask.assigned_to_user_id == assigned_to_user_id)
        return query.order_by(FulfillmentTask.created_at.desc()).all()

