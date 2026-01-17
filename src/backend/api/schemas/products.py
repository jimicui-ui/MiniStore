"""
Product schemas for request/response validation.
"""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from decimal import Decimal
from typing import Optional, List


class ProductCreate(BaseModel):
    """Product create schema."""
    store_id: int
    name: str
    base_price: Decimal = Field(..., ge=0)
    category_id: Optional[int] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    is_active: bool = True
    image_url: str = ""


class ProductUpdate(BaseModel):
    """Product update schema."""
    name: Optional[str] = None
    description: Optional[str] = None
    base_price: Optional[Decimal] = Field(None, ge=0)
    category_id: Optional[int] = None
    is_active: Optional[bool] = None
    image_url: Optional[str] = None


class ProductResponse(BaseModel):
    """Product response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    category_id: Optional[int]
    category_name: Optional[str] = None
    sku: Optional[str]
    name: str
    description: Optional[str]
    base_price: Decimal
    is_active: bool
    image_url: str
    created_at: datetime
    updated_at: datetime


class ProductOptionResponse(BaseModel):
    """Product option response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    name: str
    selection_type: str
    is_required: bool
    min_select: int
    max_select: Optional[int]
    sort_order: int

