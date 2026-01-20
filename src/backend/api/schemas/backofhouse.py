"""
BackOfHouse schemas for request/response validation.
"""
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class BackOfHouseItemResponse(BaseModel):
    """Back-of-house item response schema."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    store_id: int
    product_id: int
    on_hand_qty: int
    reserved_qty: int
    reorder_level: Optional[int]
    product_name: Optional[str] = None
    current_quantity: Optional[int] = None  # Alias for on_hand_qty
    unit_cost: Optional[float] = None


class BackOfHouseItemUpdate(BaseModel):
    """Back-of-house item update schema."""
    on_hand_qty: Optional[int] = None
    reorder_level: Optional[int] = None


class BackOfHouseAdjustmentRequest(BaseModel):
    """Back-of-house adjustment request schema."""
    quantity_delta: Optional[int] = None
    quantity_change: Optional[int] = None  # Alias for quantity_delta
    reason: Optional[str] = None
    movement_type: Optional[str] = None


class BackOfHouseMovementResponse(BaseModel):
    """Back-of-house movement response schema."""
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
