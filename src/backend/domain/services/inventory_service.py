"""
Inventory service for inventory management.
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session

from domain.models.inventory import InventoryItem, InventoryMovement
from domain.models.product import Product
from domain.exceptions import NotFoundError, ValidationError


class InventoryService:
    """Service for inventory operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_inventory_item(self, item_id: int) -> InventoryItem:
        """Get inventory item by ID."""
        item = self.db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
        if not item:
            raise NotFoundError("InventoryItem", item_id)
        return item
    
    def list_inventory_items(
        self,
        store_id: Optional[int] = None,
        product_id: Optional[int] = None
    ) -> List[InventoryItem]:
        """List inventory items with filters."""
        query = self.db.query(InventoryItem)
        
        if store_id:
            query = query.filter(InventoryItem.store_id == store_id)
        if product_id:
            query = query.filter(InventoryItem.product_id == product_id)
        
        return query.all()
    
    def update_inventory_item(
        self,
        item_id: int,
        on_hand_qty: Optional[int] = None,
        reorder_level: Optional[int] = None
    ) -> InventoryItem:
        """Update inventory item."""
        item = self.get_inventory_item(item_id)
        
        if on_hand_qty is not None:
            if on_hand_qty < 0:
                raise ValidationError("On hand quantity cannot be negative")
            item.on_hand_qty = on_hand_qty
        if reorder_level is not None:
            item.reorder_level = reorder_level
        
        self.db.commit()
        self.db.refresh(item)
        return item
    
    def adjust_inventory(
        self,
        item_id: int,
        quantity_delta: int,
        reason: Optional[str] = None,
        user_id: Optional[int] = None
    ) -> InventoryMovement:
        """Record inventory adjustment (movement)."""
        item = self.get_inventory_item(item_id)
        
        # Create movement record
        movement = InventoryMovement(
            store_id=item.store_id,
            product_id=item.product_id,
            type="adjustment",
            quantity_delta=quantity_delta,
            reason=reason,
            created_by_user_id=user_id
        )
        self.db.add(movement)
        
        # Update inventory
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
    ) -> List[InventoryMovement]:
        """List inventory movements with filters."""
        query = self.db.query(InventoryMovement)
        
        if product_id:
            query = query.filter(InventoryMovement.product_id == product_id)
        if store_id:
            query = query.filter(InventoryMovement.store_id == store_id)
        if start_date:
            query = query.filter(InventoryMovement.created_at >= start_date)
        if end_date:
            query = query.filter(InventoryMovement.created_at <= end_date)
        
        return query.order_by(InventoryMovement.created_at.desc()).all()
    
    def get_product_inventory(self, product_id: int, store_id: int) -> Optional[InventoryItem]:
        """Get product inventory status."""
        item = self.db.query(InventoryItem).filter(
            InventoryItem.product_id == product_id,
            InventoryItem.store_id == store_id
        ).first()
        return item

