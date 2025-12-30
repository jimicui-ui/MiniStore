"""
Order schemas for request/response validation.
"""
from pydantic import BaseModel, Field, EmailStr, validator
from datetime import datetime
from decimal import Decimal
from typing import Optional, List


class OrderItemOptionCreate(BaseModel):
    """Order item option create schema."""
    option_id: int
    value_id: int
    quantity: Optional[int] = 1


class OrderItemCreate(BaseModel):
    """Order item create schema."""
    product_id: int
    quantity: int = Field(..., gt=0)
    options: Optional[List[OrderItemOptionCreate]] = []
    notes: Optional[str] = None


class OrderCreate(BaseModel):
    """Order create schema."""
    store_id: int
    order_type: str = Field(..., pattern="^(dine-in|takeaway|walk-in|pickup)$")
    items: List[OrderItemCreate] = Field(..., min_items=1)
    table_id: Optional[int] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[EmailStr] = None
    discount_id: Optional[int] = None
    notes: Optional[str] = None
    ignore_store_hours: bool = False
    
    @validator('items')
    def validate_items(cls, v):
        if not v:
            raise ValueError('Order must have at least one item')
        return v


class OrderItemOptionResponse(BaseModel):
    """Order item option response schema."""
    id: int
    option_name_snapshot: str
    value_name_snapshot: str
    price_delta: Decimal
    quantity: Optional[int]
    
    class Config:
        from_attributes = True


class OrderItemResponse(BaseModel):
    """Order item response schema."""
    id: int
    product_id: int
    product_name_snapshot: str
    unit_price: Decimal
    quantity: int
    line_subtotal: Decimal
    line_discount: Decimal
    line_tax: Decimal
    line_total: Decimal
    notes: Optional[str]
    prep_station: Optional[str]
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    ready_at: Optional[datetime]
    options: List[OrderItemOptionResponse] = []
    
    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    """Order response schema."""
    id: int
    store_id: int
    order_number: str
    source: str
    order_type: str
    status: str
    table_id: Optional[int]
    customer_name: Optional[str]
    customer_phone: Optional[str]
    customer_email: Optional[str]
    notes: Optional[str]
    subtotal_amount: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    promised_ready_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []
    
    class Config:
        from_attributes = True


class OrderUpdate(BaseModel):
    """Order update schema."""
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[EmailStr] = None
    notes: Optional[str] = None


class OrderListResponse(BaseModel):
    """Order list response schema."""
    id: int
    store_id: int
    order_number: str
    source: str
    order_type: str
    status: str
    customer_name: Optional[str]
    customer_email: Optional[str]
    total_amount: Decimal
    created_at: datetime
    
    class Config:
        from_attributes = True


class OrderItemStatusUpdate(BaseModel):
    """Order item status update schema."""
    status: str = Field(..., pattern="^(pending|start_making|item_done|ready_for_pickup)$")

