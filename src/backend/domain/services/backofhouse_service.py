"""
BackOfHouse service for stock/fulfillment management.
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session

from domain.models.backofhouse import BackOfHouseItem, BackOfHouseMovement
from domain.models.product import Product
from domain.exceptions import NotFoundError, ValidationError


class BackOfHouseService:
    """Service for back-of-house (stock) operations."""

    def __init__(self, db: Session):
        self.db = db

    def get_backofhouse_item(self, item_id: int) -> BackOfHouseItem:
        """Get back-of-house item by ID."""
        item = self.db.query(BackOfHouseItem).filter(BackOfHouseItem.id == item_id).first()
        if not item:
            raise NotFoundError("BackOfHouseItem", item_id)
        return item

    def list_backofhouse_items(
        self,
        store_id: Optional[int] = None,
        product_id: Optional[int] = None
    ) -> List[BackOfHouseItem]:
        """List back-of-house items with filters."""
        query = self.db.query(BackOfHouseItem)

        if store_id:
            query = query.filter(BackOfHouseItem.store_id == store_id)
        if product_id:
            query = query.filter(BackOfHouseItem.product_id == product_id)

        return query.all()

    def update_backofhouse_item(
        self,
        item_id: int,
        on_hand_qty: Optional[int] = None,
        reorder_level: Optional[int] = None
    ) -> BackOfHouseItem:
        """Update back-of-house item."""
        item = self.get_backofhouse_item(item_id)

        if on_hand_qty is not None:
            if on_hand_qty < 0:
                raise ValidationError("On hand quantity cannot be negative")
            item.on_hand_qty = on_hand_qty
        if reorder_level is not None:
            item.reorder_level = reorder_level

        self.db.commit()
        self.db.refresh(item)
        return item

    def adjust_backofhouse(
        self,
        item_id: int,
        quantity_delta: int,
        reason: Optional[str] = None,
        user_id: Optional[int] = None
    ) -> BackOfHouseMovement:
        """Record back-of-house adjustment (movement)."""
        item = self.get_backofhouse_item(item_id)

        # Create movement record
        movement = BackOfHouseMovement(
            store_id=item.store_id,
            product_id=item.product_id,
            type="adjustment",
            quantity_delta=quantity_delta,
            reason=reason,
            created_by_user_id=user_id
        )
        self.db.add(movement)

        # Update item
        item.on_hand_qty += quantity_delta
        if item.on_hand_qty < 0:
            item.on_hand_qty = 0

        self.db.commit()
        self.db.refresh(movement)
        return movement

    def list_movements(
        self,
        product_id: Optional[int] = None,
        store_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[BackOfHouseMovement]:
        """List back-of-house movements with filters."""
        query = self.db.query(BackOfHouseMovement)

        if product_id:
            query = query.filter(BackOfHouseMovement.product_id == product_id)
        if store_id:
            query = query.filter(BackOfHouseMovement.store_id == store_id)
        if start_date:
            query = query.filter(BackOfHouseMovement.created_at >= start_date)
        if end_date:
            query = query.filter(BackOfHouseMovement.created_at <= end_date)

        return query.order_by(BackOfHouseMovement.created_at.desc()).all()

    def get_product_stock(self, product_id: int, store_id: int) -> Optional[BackOfHouseItem]:
        """Get product back-of-house (stock) status."""
        item = self.db.query(BackOfHouseItem).filter(
            BackOfHouseItem.product_id == product_id,
            BackOfHouseItem.store_id == store_id
        ).first()
        return item
