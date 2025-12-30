"""
Product options management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.product_options import (
    ProductOptionCreate,
    ProductOptionUpdate,
    ProductOptionResponse,
    ProductOptionValueCreate,
    ProductOptionValueUpdate,
    ProductOptionValueResponse
)
from domain.services.product_option_service import ProductOptionService
from domain.models.user import User

router = APIRouter(prefix="/product-options", tags=["product-options"])


@router.post("/", response_model=ProductOptionResponse, status_code=status.HTTP_201_CREATED)
async def create_product_option(
    option_data: ProductOptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create product option group."""
    service = ProductOptionService(db)
    option = service.create_option(
        store_id=option_data.store_id,
        product_id=option_data.product_id,
        name=option_data.name,
        selection_type=option_data.selection_type,
        is_required=option_data.is_required,
        min_select=option_data.min_select,
        max_select=option_data.max_select,
        sort_order=option_data.sort_order
    )
    return option


@router.put("/{option_id}", response_model=ProductOptionResponse, status_code=status.HTTP_200_OK)
async def update_product_option(
    option_id: int,
    option_update: ProductOptionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update product option group."""
    service = ProductOptionService(db)
    option = service.update_option(
        option_id=option_id,
        name=option_update.name,
        selection_type=option_update.selection_type,
        is_required=option_update.is_required,
        min_select=option_update.min_select,
        max_select=option_update.max_select,
        sort_order=option_update.sort_order
    )
    return option


@router.delete("/{option_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product_option(
    option_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete product option group."""
    service = ProductOptionService(db)
    service.delete_option(option_id)
    return None


@router.post("/{option_id}/values", response_model=ProductOptionValueResponse, status_code=status.HTTP_201_CREATED)
async def create_option_value(
    option_id: int,
    value_data: ProductOptionValueCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Add option value to an option group."""
    service = ProductOptionService(db)
    value = service.create_option_value(
        store_id=value_data.store_id,
        option_id=option_id,
        name=value_data.name,
        price_delta=float(value_data.price_delta),
        is_active=value_data.is_active,
        sort_order=value_data.sort_order
    )
    return value


@router.put("/values/{value_id}", response_model=ProductOptionValueResponse, status_code=status.HTTP_200_OK)
async def update_option_value(
    value_id: int,
    value_update: ProductOptionValueUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update option value."""
    service = ProductOptionService(db)
    value = service.update_option_value(
        value_id=value_id,
        name=value_update.name,
        price_delta=float(value_update.price_delta) if value_update.price_delta else None,
        is_active=value_update.is_active,
        sort_order=value_update.sort_order
    )
    return value


@router.delete("/values/{value_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_option_value(
    value_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete option value."""
    service = ProductOptionService(db)
    service.delete_option_value(value_id)
    return None

