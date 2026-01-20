"""
Product option schemas for request/response validation.
"""
from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from datetime import datetime
from typing import Optional, List


class ProductOptionCreate(BaseModel):
    """Product option create schema."""
    store_id: int
    product_id: int
    name: str
    selection_type: str = Field(..., pattern="^(single|multi)$")
    is_required: bool = False
    min_select: int = Field(0, ge=0)
    max_select: Optional[int] = Field(None, ge=1)
    sort_order: int = 0


class ProductOptionUpdate(BaseModel):
    """Product option update schema."""
    name: Optional[str] = None
    selection_type: Optional[str] = Field(None, pattern="^(single|multi)$")
    is_required: Optional[bool] = None
    min_select: Optional[int] = Field(None, ge=0)
    max_select: Optional[int] = Field(None, ge=1)
    sort_order: Optional[int] = None


class ProductOptionResponse(BaseModel):
    """Product option response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    product_id: int
    name: str
    selection_type: str
    is_required: bool
    min_select: int
    max_select: Optional[int]
    sort_order: int
    created_at: datetime
    updated_at: datetime


class ProductOptionValueCreate(BaseModel):
    """Product option value create schema."""
    store_id: int
    option_id: Optional[int] = None  # Comes from URL path, not JSON
    name: str
    price_delta: Decimal = 0.0
    is_active: bool = True
    sort_order: int = 0


class ProductOptionValueUpdate(BaseModel):
    """Product option value update schema."""
    name: Optional[str] = None
    price_delta: Optional[Decimal] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class ProductOptionValueResponse(BaseModel):
    """Product option value response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    option_id: int
    name: str
    price_delta: Decimal
    is_active: bool
    sort_order: int
    created_at: datetime
    updated_at: datetime


class ProductOptionWithValuesResponse(ProductOptionResponse):
    """Product option with values for cashier/order UIs."""
    values: List[ProductOptionValueResponse] = []

