"""
Category management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.categories import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse
)
from api.schemas.common import SuccessResponse, PaginatedResponse, PaginationMeta
from domain.services.category_service import CategoryService
from domain.models.user import User

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/", response_model=SuccessResponse[List[CategoryResponse]], status_code=status.HTTP_200_OK)
async def list_categories(
    store_id: int = Query(...),
    is_active: Optional[bool] = Query(None),
    language: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List categories with filters."""
    service = CategoryService(db)
    categories = service.list_categories(
        store_id=store_id,
        is_active=is_active,
        language=language
    )
    # Convert to response models
    category_responses = [CategoryResponse.model_validate(c) for c in categories]
    # Return wrapped in SuccessResponse
    return SuccessResponse(data=category_responses)


@router.get("/{category_id}", response_model=SuccessResponse[CategoryResponse], status_code=status.HTTP_200_OK)
async def get_category(
    category_id: int,
    language: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get category details."""
    service = CategoryService(db)
    category = service.get_category(category_id, language)
    category_response = CategoryResponse.model_validate(category)
    return SuccessResponse(data=category_response)


@router.post("/", response_model=SuccessResponse[CategoryResponse], status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create a new category."""
    service = CategoryService(db)
    category = service.create_category(
        store_id=category_data.store_id,
        name=category_data.name,
        sort_order=category_data.sort_order,
        is_active=category_data.is_active
    )
    category_response = CategoryResponse.model_validate(category)
    return SuccessResponse(data=category_response)


@router.put("/{category_id}", response_model=SuccessResponse[CategoryResponse], status_code=status.HTTP_200_OK)
async def update_category(
    category_id: int,
    category_update: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update category."""
    service = CategoryService(db)
    category = service.update_category(
        category_id=category_id,
        name=category_update.name,
        sort_order=category_update.sort_order,
        is_active=category_update.is_active
    )
    category_response = CategoryResponse.model_validate(category)
    return SuccessResponse(data=category_response)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete/disable category."""
    service = CategoryService(db)
    service.delete_category(category_id)
    return None

