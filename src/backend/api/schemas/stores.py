"""
Store schemas for request/response validation.
"""
from pydantic import BaseModel, Field, ConfigDict, field_validator, PlainValidator
from datetime import datetime, time
from decimal import Decimal
from typing import Optional, List, Annotated


class StoreResponse(BaseModel):
    """Store response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    name: str
    timezone: str
    currency: str
    tax_rate: Decimal
    is_open: bool
    default_language: str
    supported_languages: Optional[str]
    receipt_printer_width: Optional[int]
    address: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    icon_url: Optional[str]
    logo_url: Optional[str]
    background_image_url: Optional[str]
    theme_primary_color: Optional[str]
    theme_secondary_color: Optional[str]
    theme_text_color: Optional[str]
    theme_font_family: Optional[str]
    theme_font_size: Optional[str]
    created_at: datetime
    updated_at: datetime


class StoreUpdate(BaseModel):
    """Store update schema."""
    model_config = ConfigDict(
        validate_assignment=True,
        # Explicitly disable any automatic email validation
        str_strip_whitespace=True,
    )
    
    name: Optional[str] = None
    timezone: Optional[str] = None
    currency: Optional[str] = None
    tax_rate: Optional[float] = Field(None, ge=0, le=1)
    is_open: Optional[bool] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    receipt_printer_width: Optional[int] = Field(None, ge=58, le=112, description="Receipt printer width in mm")
    
    # Use PlainValidator to completely bypass all email validation
    # This ensures no automatic EmailStr validation is applied
    email: Annotated[
        Optional[str],
        PlainValidator(lambda v: None if v is None or (isinstance(v, str) and v.strip() == '') else str(v).strip()),
        Field(default=None, description="Store email address (allows .local domains)")
    ]


class StoreHoursUpdate(BaseModel):
    """Store hours update schema."""
    day_of_week: int = Field(..., ge=0, le=6)
    open_time: Optional[time] = None
    close_time: Optional[time] = None
    is_closed: bool = False


class StoreHoursResponse(BaseModel):
    """Store hours response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    day_of_week: int
    open_time: Optional[time]
    close_time: Optional[time]
    is_closed: bool
    created_at: datetime
    updated_at: datetime


class StoreHoursBulkUpdate(BaseModel):
    """Bulk store hours update schema."""
    hours: List[StoreHoursUpdate]


class StoreOpenStatusResponse(BaseModel):
    """Store open status response schema."""
    is_open: bool
    message: Optional[str] = None

