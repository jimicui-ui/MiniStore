"""
Discount schemas for request/response validation.
"""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from decimal import Decimal
from typing import Optional, List


class DiscountTargetCreate(BaseModel):
    """Discount target create schema."""
    target_type: str = Field(..., pattern="^(product|category|order)$")
    target_id: Optional[int] = None


class DiscountCreate(BaseModel):
    """Discount create schema."""
    store_id: int
    name: str
    type: str = Field(..., pattern="^(percent|fixed)$")
    value: Decimal = Field(..., gt=0)
    is_active: bool = True
    start_at: Optional[datetime] = None
    end_at: Optional[datetime] = None
    targets: Optional[List[DiscountTargetCreate]] = None


class DiscountUpdate(BaseModel):
    """Discount update schema."""
    name: Optional[str] = None
    type: Optional[str] = Field(None, pattern="^(percent|fixed)$")
    value: Optional[Decimal] = Field(None, gt=0)
    is_active: Optional[bool] = None
    start_at: Optional[datetime] = None
    end_at: Optional[datetime] = None


class DiscountResponse(BaseModel):
    """Discount response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    name: str
    type: str
    value: Decimal
    is_active: bool
    start_at: Optional[datetime]
    end_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

