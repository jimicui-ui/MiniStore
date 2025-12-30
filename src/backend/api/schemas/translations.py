"""
Translation schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class ProductTranslationCreate(BaseModel):
    """Product translation create/update schema."""
    language_code: str = Field(..., pattern="^(en|fr|zh)$")
    name: str
    description: Optional[str] = None


class ProductTranslationResponse(BaseModel):
    """Product translation response schema."""
    id: int
    product_id: int
    language_code: str
    name: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class CategoryTranslationCreate(BaseModel):
    """Category translation create/update schema."""
    language_code: str = Field(..., pattern="^(en|fr|zh)$")
    name: str


class CategoryTranslationResponse(BaseModel):
    """Category translation response schema."""
    id: int
    category_id: int
    language_code: str
    name: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProductOptionTranslationCreate(BaseModel):
    """Product option translation create/update schema."""
    language_code: str = Field(..., pattern="^(en|fr|zh)$")
    name: str


class ProductOptionTranslationResponse(BaseModel):
    """Product option translation response schema."""
    id: int
    option_id: int
    language_code: str
    name: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProductOptionValueTranslationCreate(BaseModel):
    """Product option value translation create/update schema."""
    language_code: str = Field(..., pattern="^(en|fr|zh)$")
    name: str


class ProductOptionValueTranslationResponse(BaseModel):
    """Product option value translation response schema."""
    id: int
    value_id: int
    language_code: str
    name: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DiscountTranslationCreate(BaseModel):
    """Discount translation create/update schema."""
    language_code: str = Field(..., pattern="^(en|fr|zh)$")
    name: str


class DiscountTranslationResponse(BaseModel):
    """Discount translation response schema."""
    id: int
    discount_id: int
    language_code: str
    name: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class StoreLanguagesUpdate(BaseModel):
    """Store languages configuration update schema."""
    default_language: str = Field(..., pattern="^(en|fr|zh)$")
    supported_languages: Optional[str] = None


class StoreLanguagesResponse(BaseModel):
    """Store languages configuration response schema."""
    default_language: str
    supported_languages: Optional[str]

