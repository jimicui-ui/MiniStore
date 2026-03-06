"""
Fulfillment workflow API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import Optional, List

from api.dependencies import get_db, get_current_user
from api.schemas.fulfillment import FulfillmentTaskResponse
from domain.services.fulfillment_service import FulfillmentService
from domain.models.user import User

router = APIRouter(prefix="/fulfillment", tags=["fulfillment"])


@router.post("/orders/{order_id}/start", response_model=FulfillmentTaskResponse, status_code=status.HTTP_200_OK)
async def start_fulfillment(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mark order as working and assign to user."""
    service = FulfillmentService(db)
    task = service.start_fulfillment(order_id, current_user.id)
    return task


@router.get("/orders/{order_id}/task", response_model=FulfillmentTaskResponse, status_code=status.HTTP_200_OK)
async def get_fulfillment_task(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get fulfillment task for an order."""
    service = FulfillmentService(db)
    task = service.get_fulfillment_task(order_id)
    return task


@router.get("/tasks", response_model=List[FulfillmentTaskResponse], status_code=status.HTTP_200_OK)
async def list_fulfillment_tasks(
    store_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    assigned_to_user_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List fulfillment tasks with filters."""
    service = FulfillmentService(db)
    tasks = service.list_fulfillment_tasks(
        store_id=store_id,
        status=status,
        assigned_to_user_id=assigned_to_user_id
    )
    return tasks


@router.get("/queue", response_model=List[FulfillmentTaskResponse], status_code=status.HTTP_200_OK)
async def get_prep_queue(
    store_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    assigned_to_user_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get prep queue (pending orders)."""
    service = FulfillmentService(db)
    tasks = service.list_fulfillment_tasks(
        store_id=store_id,
        status=status or "preparing",
        assigned_to_user_id=assigned_to_user_id
    )
    return tasks


@router.get("/tasks/{task_id}", response_model=FulfillmentTaskResponse, status_code=status.HTTP_200_OK)
async def get_fulfillment_task_by_id(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get fulfillment task details."""
    from domain.models.fulfillment import FulfillmentTask
    from domain.exceptions import NotFoundError

    task = (
        db.query(FulfillmentTask)
        .options(joinedload(FulfillmentTask.assigned_user))
        .filter(FulfillmentTask.id == task_id)
        .first()
    )
    if not task:
        raise NotFoundError("FulfillmentTask", task_id)
    return task


@router.put("/tasks/{task_id}/assign", response_model=FulfillmentTaskResponse, status_code=status.HTTP_200_OK)
async def assign_fulfillment_task(
    task_id: int,
    assign_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Reassign task to different user."""
    from domain.models.fulfillment import FulfillmentTask
    from domain.exceptions import NotFoundError

    task = (
        db.query(FulfillmentTask)
        .options(joinedload(FulfillmentTask.assigned_user))
        .filter(FulfillmentTask.id == task_id)
        .first()
    )
    if not task:
        raise NotFoundError("FulfillmentTask", task_id)
    
    user_id = assign_data.get("user_id")
    if user_id:
        task.assigned_to_user_id = user_id
    else:
        task.assigned_to_user_id = current_user.id
    
    db.commit()
    db.refresh(task)
    return task


@router.put("/tasks/{task_id}/ready", response_model=FulfillmentTaskResponse, status_code=status.HTTP_200_OK)
async def mark_task_ready(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mark order as ready for pickup."""
    from domain.models.fulfillment import FulfillmentTask
    from domain.models.order import OrderItem
    from domain.exceptions import NotFoundError
    from datetime import datetime, timezone
    
    task = (
        db.query(FulfillmentTask)
        .options(joinedload(FulfillmentTask.assigned_user))
        .filter(FulfillmentTask.id == task_id)
        .first()
    )
    if not task:
        raise NotFoundError("FulfillmentTask", task_id)

    # Mark all items as ready_for_pickup
    order = task.order
    for item in order.items:
        if item.status != "ready_for_pickup":
            item.status = "ready_for_pickup"
            item.ready_at = datetime.now(timezone.utc)
    
    # Auto-update order status
    from domain.services.order_service import OrderService
    service = OrderService(db)
    service._auto_update_order_status(order)
    
    task.status = "ready"
    task.ready_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(task)
    return task


@router.put("/tasks/{task_id}/complete", response_model=FulfillmentTaskResponse, status_code=status.HTTP_200_OK)
async def complete_fulfillment_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mark order as completed."""
    from domain.models.fulfillment import FulfillmentTask
    from domain.exceptions import NotFoundError
    from datetime import datetime, timezone

    task = (
        db.query(FulfillmentTask)
        .options(joinedload(FulfillmentTask.assigned_user))
        .filter(FulfillmentTask.id == task_id)
        .first()
    )
    if not task:
        raise NotFoundError("FulfillmentTask", task_id)

    task.status = "completed"
    task.completed_at = datetime.now(timezone.utc)
    
    # Update order status to Completed if paid
    if task.order.status == "Paid":
        task.order.status = "Completed"
    
    db.commit()
    db.refresh(task)
    return task


@router.put("/tasks/{task_id}/cancel", response_model=FulfillmentTaskResponse, status_code=status.HTTP_200_OK)
async def cancel_fulfillment_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cancel fulfillment task."""
    from domain.models.fulfillment import FulfillmentTask
    from domain.exceptions import NotFoundError

    task = (
        db.query(FulfillmentTask)
        .options(joinedload(FulfillmentTask.assigned_user))
        .filter(FulfillmentTask.id == task_id)
        .first()
    )
    if not task:
        raise NotFoundError("FulfillmentTask", task_id)

    task.status = "cancelled"
    
    db.commit()
    db.refresh(task)
    return task

