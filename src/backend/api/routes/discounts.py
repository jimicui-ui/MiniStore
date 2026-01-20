"""
Discount management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from api.dependencies import get_db, get_current_user, require_admin, require_cashier_or_admin
from api.schemas.discounts import (
    DiscountCreate,
    DiscountUpdate,
    DiscountResponse
)
from api.schemas.orders import OrderResponse
from api.schemas.common import SuccessResponse
from pydantic import BaseModel
from domain.services.discount_service import DiscountService
from domain.models.user import User

router = APIRouter(prefix="/discounts", tags=["discounts"])


@router.post("/", response_model=SuccessResponse[DiscountResponse], status_code=status.HTTP_201_CREATED)
async def create_discount(
    discount_data: DiscountCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create a new discount."""
    service = DiscountService(db)
    
    targets = None
    if discount_data.targets:
        targets = [
            {
                "target_type": target.target_type,
                "target_id": target.target_id
            }
            for target in discount_data.targets
        ]
    
    discount = service.create_discount(
        store_id=discount_data.store_id,
        name=discount_data.name,
        type=discount_data.type,
        value=discount_data.value,
        is_active=discount_data.is_active,
        start_at=discount_data.start_at,
        end_at=discount_data.end_at,
        targets=targets
    )
    discount_response = DiscountResponse.model_validate(discount)
    return SuccessResponse(data=discount_response)


@router.get("/", response_model=SuccessResponse[List[DiscountResponse]], status_code=status.HTTP_200_OK)
async def list_discounts(
    store_id: int = Query(...),
    is_active: Optional[bool] = Query(None),
    from_date: Optional[str] = Query(None, description="Filter discounts valid on or after this date (YYYY-MM-DD)"),
    to_date: Optional[str] = Query(None, description="Filter discounts valid on or before this date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List discounts with filters (store, active, date range)."""
    service = DiscountService(db)
    discounts = service.list_discounts(
        store_id=store_id,
        is_active=is_active,
        from_date=from_date,
        to_date=to_date
    )
    # Convert to response models
    discount_responses = [DiscountResponse.model_validate(d) for d in discounts]
    # Return wrapped in SuccessResponse
    return SuccessResponse(data=discount_responses)


@router.get("/{discount_id}", response_model=SuccessResponse[DiscountResponse], status_code=status.HTTP_200_OK)
async def get_discount(
    discount_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get discount details."""
    service = DiscountService(db)
    discount = service.get_discount(discount_id)
    discount_response = DiscountResponse.model_validate(discount)
    return SuccessResponse(data=discount_response)


@router.put("/{discount_id}", response_model=SuccessResponse[DiscountResponse], status_code=status.HTTP_200_OK)
async def update_discount(
    discount_id: int,
    discount_update: DiscountUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update discount."""
    service = DiscountService(db)
    discount = service.update_discount(
        discount_id=discount_id,
        name=discount_update.name,
        type=discount_update.type,
        value=discount_update.value,
        is_active=discount_update.is_active,
        start_at=discount_update.start_at,
        end_at=discount_update.end_at
    )
    discount_response = DiscountResponse.model_validate(discount)
    return SuccessResponse(data=discount_response)


class DiscountApplyBody(BaseModel):
    order_id: int


@router.post("/{discount_id}/apply", status_code=status.HTTP_200_OK)
async def apply_discount_to_order(
    discount_id: int,
    body: DiscountApplyBody,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Apply discount to an existing order (requirement §10.1.4)."""
    from domain.services.order_service import OrderService
    order_id = body.order_id
    discount_service = DiscountService(db)
    discount_service.get_discount(discount_id)  # validate exists
    order_service = OrderService(db)
    order = order_service.update_order(order_id=order_id, discount_id=discount_id)
    return {"data": OrderResponse.model_validate(order), "message": "Discount applied"}


@router.delete("/{discount_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_discount(
    discount_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete/disable discount."""
    service = DiscountService(db)
    service.delete_discount(discount_id)
    return None

