"""
UI label translation schemas.
"""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional


class UILabelCreate(BaseModel):
    """UI label create/update schema."""
    label_key: str = Field(..., min_length=1)
    language_code: str = Field(..., pattern="^(en|fr|zh)$")
    label_value: str = Field(..., min_length=1)


class UILabelResponse(BaseModel):
    """UI label response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    label_key: str
    language_code: str
    label_value: str
    created_at: datetime
    updated_at: datetime

