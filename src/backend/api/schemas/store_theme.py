"""
Store theme schemas.
"""
from pydantic import BaseModel
from typing import Optional


class StoreThemeUpdate(BaseModel):
    """Store theme update schema."""
    theme_primary_color: Optional[str] = None
    theme_secondary_color: Optional[str] = None
    theme_text_color: Optional[str] = None
    theme_font_family: Optional[str] = None
    theme_font_size: Optional[str] = None

