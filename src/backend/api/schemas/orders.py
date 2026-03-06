"""
Order schemas for request/response validation.
"""
from pydantic import BaseModel, Field, EmailStr, field_validator, ConfigDict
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
    items: List[OrderItemCreate] = Field(..., min_length=1)
    table_id: Optional[int] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[EmailStr] = None
    discount_id: Optional[int] = None
    notes: Optional[str] = None
    ignore_store_hours: bool = False
    
    @field_validator('items')
    @classmethod
    def validate_items(cls, v):
        if not v:
            raise ValueError('Order must have at least one item')
        return v


class OrderItemOptionResponse(BaseModel):
    """Order item option response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    option_name_snapshot: str
    value_name_snapshot: str
    price_delta: Decimal
    quantity: Optional[int]


class OrderItemResponse(BaseModel):
    """Order item response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    product_id: int
    product_name_snapshot: str
    product_description_snapshot: Optional[str] = None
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


class OrderResponse(BaseModel):
    """Order response schema."""
    model_config = ConfigDict(from_attributes=True)
    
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
    discount_id: Optional[int] = None
    subtotal_amount: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    promised_ready_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []


class OrderUpdate(BaseModel):
    """Order update schema."""
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[EmailStr] = None
    notes: Optional[str] = None
    discount_id: Optional[int] = None  # None = remove discount; int = apply that discount


class OrderListResponse(BaseModel):
    """Order list response schema."""
    model_config = ConfigDict(from_attributes=True)
    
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


class OrderItemStatusUpdate(BaseModel):
    """Order item status update schema."""
    status: str = Field(..., pattern="^(pending|start_making|item_done|ready_for_pickup)$")

