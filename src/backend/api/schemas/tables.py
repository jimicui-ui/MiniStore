"""
Table and QR code schemas for request/response validation.
"""
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class TableCreate(BaseModel):
    """Table create schema."""
    store_id: int
    name_or_number: str
    area: Optional[str] = None
    capacity: Optional[int] = None
    is_active: bool = True


class TableUpdate(BaseModel):
    """Table update schema."""
    name_or_number: Optional[str] = None
    area: Optional[str] = None
    capacity: Optional[int] = None
    is_active: Optional[bool] = None


class TableResponse(BaseModel):
    """Table response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    name_or_number: str
    area: Optional[str]
    capacity: Optional[int]
    is_active: bool
    created_at: datetime
    updated_at: datetime


class QRCodeResolveResponse(BaseModel):
    """QR code resolve response schema."""
    store_id: int
    table_id: Optional[int]
    table: Optional[dict] = None

