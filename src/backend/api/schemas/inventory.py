"""
Inventory schemas for request/response validation.
"""
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class InventoryItemResponse(BaseModel):
    """Inventory item response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    product_id: int
    on_hand_qty: int
    reserved_qty: int
    reorder_level: Optional[int]


class InventoryItemUpdate(BaseModel):
    """Inventory item update schema."""
    on_hand_qty: Optional[int] = None
    reorder_level: Optional[int] = None


class InventoryAdjustmentRequest(BaseModel):
    """Inventory adjustment request schema."""
    quantity_delta: int
    reason: Optional[str] = None


class InventoryMovementResponse(BaseModel):
    """Inventory movement response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    product_id: int
    type: str
    quantity_delta: int
    reason: Optional[str]
    order_id: Optional[int]
    created_at: datetime
    created_by_user_id: Optional[int]

