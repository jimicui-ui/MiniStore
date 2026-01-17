"""
Translation management API routes.
"""
import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.translations import (
    ProductTranslationCreate,
    ProductTranslationResponse,
    CategoryTranslationCreate,
    CategoryTranslationResponse,
    ProductOptionTranslationCreate,
    ProductOptionTranslationResponse,
    ProductOptionValueTranslationCreate,
    ProductOptionValueTranslationResponse,
    DiscountTranslationCreate,
    DiscountTranslationResponse,
    StoreLanguagesUpdate,
    StoreLanguagesResponse
)
from domain.services.translation_service import TranslationService
from domain.models.store import Store
from domain.models.user import User

router = APIRouter(prefix="", tags=["translations"])


# Product Translations
@router.get("/products/{product_id}/translations", response_model=List[ProductTranslationResponse], status_code=status.HTTP_200_OK)
async def get_product_translations(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all translations for product."""
    service = TranslationService(db)
    translations = service.get_product_translations(product_id)
    return translations


@router.post("/products/{product_id}/translations", response_model=ProductTranslationResponse, status_code=status.HTTP_200_OK)
async def create_or_update_product_translation(
    product_id: int,
    translation_data: ProductTranslationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create/update product translation."""
    service = TranslationService(db)
    translation = service.create_or_update_product_translation(
        product_id=product_id,
        language_code=translation_data.language_code,
        name=translation_data.name,
        description=translation_data.description
    )
    return translation


@router.delete("/products/{product_id}/translations/{language_code}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product_translation(
    product_id: int,
    language_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete product translation."""
    service = TranslationService(db)
    service.delete_product_translation(product_id, language_code)
    return None


# Category Translations
@router.get("/categories/{category_id}/translations", response_model=List[CategoryTranslationResponse], status_code=status.HTTP_200_OK)
async def get_category_translations(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all translations for category."""
    service = TranslationService(db)
    translations = service.get_category_translations(category_id)
    return translations


@router.post("/categories/{category_id}/translations", response_model=CategoryTranslationResponse, status_code=status.HTTP_200_OK)
async def create_or_update_category_translation(
    category_id: int,
    translation_data: CategoryTranslationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create/update category translation."""
    service = TranslationService(db)
    translation = service.create_or_update_category_translation(
        category_id=category_id,
        language_code=translation_data.language_code,
        name=translation_data.name
    )
    return translation


@router.delete("/categories/{category_id}/translations/{language_code}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category_translation(
    category_id: int,
    language_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete category translation."""
    service = TranslationService(db)
    service.delete_category_translation(category_id, language_code)
    return None


# Product Option Translations
@router.get("/product-options/{option_id}/translations", response_model=List[ProductOptionTranslationResponse], status_code=status.HTTP_200_OK)
async def get_product_option_translations(
    option_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all translations for product option."""
    service = TranslationService(db)
    translations = service.get_product_option_translations(option_id)
    return translations


@router.post("/product-options/{option_id}/translations", response_model=ProductOptionTranslationResponse, status_code=status.HTTP_200_OK)
async def create_or_update_product_option_translation(
    option_id: int,
    translation_data: ProductOptionTranslationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create/update product option translation."""
    service = TranslationService(db)
    translation = service.create_or_update_product_option_translation(
        option_id=option_id,
        language_code=translation_data.language_code,
        name=translation_data.name
    )
    return translation


# Product Option Value Translations
@router.get("/product-option-values/{value_id}/translations", response_model=List[ProductOptionValueTranslationResponse], status_code=status.HTTP_200_OK)
async def get_product_option_value_translations(
    value_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all translations for option value."""
    service = TranslationService(db)
    translations = service.get_product_option_value_translations(value_id)
    return translations


@router.post("/product-option-values/{value_id}/translations", response_model=ProductOptionValueTranslationResponse, status_code=status.HTTP_200_OK)
async def create_or_update_product_option_value_translation(
    value_id: int,
    translation_data: ProductOptionValueTranslationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create/update option value translation."""
    service = TranslationService(db)
    translation = service.create_or_update_product_option_value_translation(
        value_id=value_id,
        language_code=translation_data.language_code,
        name=translation_data.name
    )
    return translation


# Discount Translations
@router.get("/discounts/{discount_id}/translations", response_model=List[DiscountTranslationResponse], status_code=status.HTTP_200_OK)
async def get_discount_translations(
    discount_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all translations for discount."""
    service = TranslationService(db)
    translations = service.get_discount_translations(discount_id)
    return translations


@router.post("/discounts/{discount_id}/translations", response_model=DiscountTranslationResponse, status_code=status.HTTP_200_OK)
async def create_or_update_discount_translation(
    discount_id: int,
    translation_data: DiscountTranslationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create/update discount translation."""
    service = TranslationService(db)
    translation = service.create_or_update_discount_translation(
        discount_id=discount_id,
        language_code=translation_data.language_code,
        name=translation_data.name
    )
    return translation


# Store Languages Configuration
@router.get("/stores/{store_id}/languages", status_code=status.HTTP_200_OK)
async def get_store_languages(
    store_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get supported languages and default language."""
    store = db.query(Store).filter(Store.id == store_id).first()
    if not store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")
    
    # Parse supported_languages if it's a string (JSON array or comma-separated)
    supported_languages_list = []
    if store.supported_languages:
        if isinstance(store.supported_languages, str):
            # Try to parse as JSON first
            try:
                supported_languages_list = json.loads(store.supported_languages)
            except (json.JSONDecodeError, TypeError):
                # If not JSON, try comma-separated
                supported_languages_list = [lang.strip() for lang in store.supported_languages.split(',') if lang.strip()]
        else:
            supported_languages_list = store.supported_languages
    
    return {
        "data": {
            "default_language": store.default_language,
            "supported_languages": supported_languages_list if supported_languages_list else [store.default_language]
        }
    }


@router.put("/stores/{store_id}/languages", status_code=status.HTTP_200_OK)
async def update_store_languages(
    store_id: int,
    languages_data: StoreLanguagesUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update supported languages configuration."""
    store = db.query(Store).filter(Store.id == store_id).first()
    if not store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")
    
    store.default_language = languages_data.default_language
    if languages_data.supported_languages is not None:
        # Convert list to JSON string if it's a list
        if isinstance(languages_data.supported_languages, list):
            store.supported_languages = json.dumps(languages_data.supported_languages)
        else:
            store.supported_languages = languages_data.supported_languages
    
    db.commit()
    db.refresh(store)
    
    # Parse supported_languages if it's a string (JSON array or comma-separated)
    supported_languages_list = []
    if store.supported_languages:
        if isinstance(store.supported_languages, str):
            # Try to parse as JSON first
            try:
                supported_languages_list = json.loads(store.supported_languages)
            except (json.JSONDecodeError, TypeError):
                # If not JSON, try comma-separated
                supported_languages_list = [lang.strip() for lang in store.supported_languages.split(',') if lang.strip()]
        else:
            supported_languages_list = store.supported_languages
    
    return {
        "data": {
            "default_language": store.default_language,
            "supported_languages": supported_languages_list if supported_languages_list else [store.default_language]
        }
    }

