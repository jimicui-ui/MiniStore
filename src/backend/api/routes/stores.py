"""
Store management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.stores import (
    StoreResponse,
    StoreUpdate,
    StoreHoursResponse,
    StoreHoursBulkUpdate,
    StoreOpenStatusResponse
)
from api.schemas.common import SuccessResponse
from domain.services.store_service import StoreService
from domain.models.user import User

router = APIRouter(prefix="/stores", tags=["stores"])


@router.get("/", status_code=status.HTTP_200_OK)
async def list_stores(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List all stores (admin only)."""
    from domain.models.store import Store
    stores = db.query(Store).all()
    store_responses = [StoreResponse.model_validate(s) for s in stores]
    return {"data": store_responses}


@router.get("/{store_id}", status_code=status.HTTP_200_OK)
async def get_store(
    store_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get store details."""
    service = StoreService(db)
    store = service.get_store(store_id)
    store_response = StoreResponse.model_validate(store)
    return {"data": store_response}


@router.put("/{store_id}", status_code=status.HTTP_200_OK)
async def update_store(
    store_id: int,
    store_update: StoreUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update store settings."""
    service = StoreService(db)
    
    # Always pass all fields - the service will handle None values for nullable fields
    # This allows clearing fields by setting them to None
    store = service.update_store(
        store_id=store_id,
        name=store_update.name,
        timezone=store_update.timezone,
        currency=store_update.currency,
        tax_rate=store_update.tax_rate,
        is_open=store_update.is_open,
        address=store_update.address,  # Can be None to clear
        phone=store_update.phone,  # Can be None to clear
        email=store_update.email,  # Can be None to clear
        receipt_printer_width=store_update.receipt_printer_width
    )
    store_response = StoreResponse.model_validate(store)
    return {"data": store_response}


@router.get("/{store_id}/hours", status_code=status.HTTP_200_OK)
async def get_store_hours(
    store_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get store operating hours."""
    service = StoreService(db)
    hours = service.get_store_hours(store_id)
    hours_responses = [StoreHoursResponse.model_validate(h) for h in hours]
    return {"data": hours_responses}


@router.put("/{store_id}/hours", status_code=status.HTTP_200_OK)
async def update_store_hours(
    store_id: int,
    hours_update: StoreHoursBulkUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update store operating hours."""
    service = StoreService(db)
    
    hours_data = [
        {
            "day_of_week": hour.day_of_week,
            "open_time": hour.open_time,
            "close_time": hour.close_time,
            "is_closed": hour.is_closed
        }
        for hour in hours_update.hours
    ]
    
    hours = service.update_store_hours(store_id, hours_data)
    hours_responses = [StoreHoursResponse.model_validate(h) for h in hours]
    return {"data": hours_responses}


@router.get("/{store_id}/is-open", status_code=status.HTTP_200_OK)
async def check_store_open(
    store_id: int,
    db: Session = Depends(get_db)
):
    """Check if store is currently open."""
    service = StoreService(db)
    is_open = service.is_store_open(store_id)
    
    response = StoreOpenStatusResponse(
        is_open=is_open,
        message="Store is open" if is_open else "Store is closed"
    )
    return {"data": response}


@router.get("/{store_id}/settings", status_code=status.HTTP_200_OK)
async def get_store_settings(
    store_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get store settings (branding, tax, etc.)."""
    service = StoreService(db)
    store = service.get_store(store_id)
    store_response = StoreResponse.model_validate(store)
    return {"data": store_response}


@router.put("/{store_id}/branding/theme", status_code=status.HTTP_200_OK)
async def update_store_theme(
    store_id: int,
    theme_update: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update theme settings (colors, fonts)."""
    service = StoreService(db)
    store = service.get_store(store_id)
    
    if "theme_primary_color" in theme_update:
        store.theme_primary_color = theme_update["theme_primary_color"]
    if "theme_secondary_color" in theme_update:
        store.theme_secondary_color = theme_update["theme_secondary_color"]
    if "theme_text_color" in theme_update:
        store.theme_text_color = theme_update["theme_text_color"]
    if "theme_font_family" in theme_update:
        store.theme_font_family = theme_update["theme_font_family"]
    if "theme_font_size" in theme_update:
        store.theme_font_size = theme_update["theme_font_size"]
    
    db.commit()
    db.refresh(store)
    store_response = StoreResponse.model_validate(store)
    return {"data": store_response}

