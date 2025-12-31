"""
Category schemas for request/response validation.
"""
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class CategoryCreate(BaseModel):
    """Category create schema."""
    store_id: int
    name: str
    sort_order: int = 0
    is_active: bool = True


class CategoryUpdate(BaseModel):
    """Category update schema."""
    name: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class CategoryResponse(BaseModel):
    """Category response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    name: str
    sort_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

