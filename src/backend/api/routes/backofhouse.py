"""
BackOfHouse management API routes (stock/fulfillment).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.backofhouse import (
    BackOfHouseItemResponse,
    BackOfHouseItemUpdate,
    BackOfHouseAdjustmentRequest,
    BackOfHouseMovementResponse
)
from domain.services.backofhouse_service import BackOfHouseService
from domain.models.user import User

router = APIRouter(prefix="/backofhouse", tags=["backofhouse"])


@router.get("/items", status_code=status.HTTP_200_OK)
async def list_backofhouse_items(
    store_id: Optional[int] = Query(None),
    product_id: Optional[int] = Query(None),
    low_stock: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List back-of-house items with filters."""
    from sqlalchemy.orm import joinedload
    from domain.models.backofhouse import BackOfHouseItem
    from domain.models.product import Product

    query = db.query(BackOfHouseItem).options(joinedload(BackOfHouseItem.product))

    if store_id:
        query = query.filter(BackOfHouseItem.store_id == store_id)
    if product_id:
        query = query.filter(BackOfHouseItem.product_id == product_id)
    if low_stock:
        query = query.filter(BackOfHouseItem.on_hand_qty <= BackOfHouseItem.reorder_level)
    if search:
        query = query.join(Product).filter(Product.name.ilike(f"%{search}%"))

    items = query.all()

    # Convert to response format with product information
    item_responses = []
    for item in items:
        item_dict = BackOfHouseItemResponse.model_validate(item).model_dump()
        item_dict['current_quantity'] = item.on_hand_qty
        if item.product:
            item_dict['product_name'] = item.product.name
            item_dict['unit_cost'] = float(item.product.base_price) if item.product.base_price else None
        item_responses.append(item_dict)

    return item_responses


@router.get("/items/{item_id}", response_model=BackOfHouseItemResponse, status_code=status.HTTP_200_OK)
async def get_backofhouse_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get back-of-house item details."""
    service = BackOfHouseService(db)
    item = service.get_backofhouse_item(item_id)
    return item


@router.put("/items/{item_id}", response_model=BackOfHouseItemResponse, status_code=status.HTTP_200_OK)
async def update_backofhouse_item(
    item_id: int,
    item_update: BackOfHouseItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update back-of-house item (on_hand_qty, reorder_level)."""
    service = BackOfHouseService(db)
    item = service.update_backofhouse_item(
        item_id=item_id,
        on_hand_qty=item_update.on_hand_qty,
        reorder_level=item_update.reorder_level
    )
    return item


@router.post("/items/{item_id}/adjust", response_model=BackOfHouseMovementResponse, status_code=status.HTTP_201_CREATED)
async def adjust_backofhouse(
    item_id: int,
    adjustment: BackOfHouseAdjustmentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Record back-of-house adjustment (movement)."""
    service = BackOfHouseService(db)
    # Support both quantity_delta and quantity_change
    quantity_delta = adjustment.quantity_delta if adjustment.quantity_delta is not None else adjustment.quantity_change
    if quantity_delta is None:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="quantity_delta or quantity_change is required")

    movement = service.adjust_backofhouse(
        item_id=item_id,
        quantity_delta=quantity_delta,
        reason=adjustment.reason or 'Manual adjustment',
        user_id=current_user.id
    )
    return movement


@router.get("/movements", response_model=List[BackOfHouseMovementResponse], status_code=status.HTTP_200_OK)
async def list_backofhouse_movements(
    product_id: Optional[int] = Query(None),
    store_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List back-of-house movements with filters."""
    service = BackOfHouseService(db)
    movements = service.list_movements(
        product_id=product_id,
        store_id=store_id,
        start_date=start_date,
        end_date=end_date
    )
    return movements


@router.get("/products/{product_id}/stock", response_model=Optional[BackOfHouseItemResponse], status_code=status.HTTP_200_OK)
async def get_product_stock(
    product_id: int,
    store_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get product back-of-house (stock) status."""
    service = BackOfHouseService(db)
    item = service.get_product_stock(product_id, store_id)
    return item
