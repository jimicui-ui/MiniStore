"""
UI label management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.ui_labels import UILabelCreate, UILabelResponse
from domain.services.ui_label_service import UILabelService
from domain.models.user import User

router = APIRouter(prefix="/stores", tags=["ui-labels"])


@router.get("/{store_id}/ui-labels", response_model=List[UILabelResponse], status_code=status.HTTP_200_OK)
async def list_ui_labels(
    store_id: int,
    language: Optional[str] = Query(None, pattern="^(en|fr|zh)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all UI labels for store."""
    service = UILabelService(db)
    labels = service.list_labels(store_id, language)
    return labels


@router.get("/{store_id}/ui-labels/{label_key}", response_model=UILabelResponse, status_code=status.HTTP_200_OK)
async def get_ui_label(
    store_id: int,
    label_key: str,
    language: Optional[str] = Query("en", pattern="^(en|fr|zh)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get specific UI label."""
    service = UILabelService(db)
    label = service.get_label(store_id, label_key, language)
    
    if not label:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="UI label not found"
        )
    
    return label


@router.post("/{store_id}/ui-labels", response_model=UILabelResponse, status_code=status.HTTP_200_OK)
async def create_or_update_ui_label(
    store_id: int,
    label_data: UILabelCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create/update UI label translation."""
    service = UILabelService(db)
    label = service.create_or_update_label(
        store_id=store_id,
        label_key=label_data.label_key,
        language_code=label_data.language_code,
        label_value=label_data.label_value
    )
    return label


@router.delete("/{store_id}/ui-labels/{label_key}/{language_code}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ui_label(
    store_id: int,
    label_key: str,
    language_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete UI label translation."""
    service = UILabelService(db)
    service.delete_label(store_id, label_key, language_code)
    return None

