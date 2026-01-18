"""
Inventory management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.inventory import (
    InventoryItemResponse,
    InventoryItemUpdate,
    InventoryAdjustmentRequest,
    InventoryMovementResponse
)
from domain.services.inventory_service import InventoryService
from domain.models.user import User

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("/items", status_code=status.HTTP_200_OK)
async def list_inventory_items(
    store_id: Optional[int] = Query(None),
    product_id: Optional[int] = Query(None),
    low_stock: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List inventory items with filters."""
    from sqlalchemy.orm import joinedload
    from domain.models.inventory import InventoryItem
    from domain.models.product import Product
    
    query = db.query(InventoryItem).options(joinedload(InventoryItem.product))
    
    if store_id:
        query = query.filter(InventoryItem.store_id == store_id)
    if product_id:
        query = query.filter(InventoryItem.product_id == product_id)
    if low_stock:
        query = query.filter(InventoryItem.on_hand_qty <= InventoryItem.reorder_level)
    if search:
        query = query.join(Product).filter(Product.name.ilike(f"%{search}%"))
    
    items = query.all()
    
    # Convert to response format with product information
    item_responses = []
    for item in items:
        item_dict = InventoryItemResponse.model_validate(item).model_dump()
        item_dict['current_quantity'] = item.on_hand_qty
        if item.product:
            item_dict['product_name'] = item.product.name
            item_dict['unit_cost'] = float(item.product.base_price) if item.product.base_price else None
        item_responses.append(item_dict)
    
    return item_responses


@router.get("/items/{item_id}", response_model=InventoryItemResponse, status_code=status.HTTP_200_OK)
async def get_inventory_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get inventory item details."""
    service = InventoryService(db)
    item = service.get_inventory_item(item_id)
    return item


@router.put("/items/{item_id}", response_model=InventoryItemResponse, status_code=status.HTTP_200_OK)
async def update_inventory_item(
    item_id: int,
    item_update: InventoryItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update inventory (on_hand_qty, reorder_level)."""
    service = InventoryService(db)
    item = service.update_inventory_item(
        item_id=item_id,
        on_hand_qty=item_update.on_hand_qty,
        reorder_level=item_update.reorder_level
    )
    return item


@router.post("/items/{item_id}/adjust", response_model=InventoryMovementResponse, status_code=status.HTTP_201_CREATED)
async def adjust_inventory(
    item_id: int,
    adjustment: InventoryAdjustmentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Record inventory adjustment (movement)."""
    service = InventoryService(db)
    # Support both quantity_delta and quantity_change
    quantity_delta = adjustment.quantity_delta if adjustment.quantity_delta is not None else adjustment.quantity_change
    if quantity_delta is None:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="quantity_delta or quantity_change is required")
    
    movement = service.adjust_inventory(
        item_id=item_id,
        quantity_delta=quantity_delta,
        reason=adjustment.reason or 'Manual adjustment',
        user_id=current_user.id
    )
    return movement


@router.get("/movements", response_model=List[InventoryMovementResponse], status_code=status.HTTP_200_OK)
async def list_inventory_movements(
    product_id: Optional[int] = Query(None),
    store_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List inventory movements with filters."""
    service = InventoryService(db)
    movements = service.list_movements(
        product_id=product_id,
        store_id=store_id,
        start_date=start_date,
        end_date=end_date
    )
    return movements


@router.get("/products/{product_id}/inventory", response_model=Optional[InventoryItemResponse], status_code=status.HTTP_200_OK)
async def get_product_inventory(
    product_id: int,
    store_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get product inventory status."""
    service = InventoryService(db)
    item = service.get_product_inventory(product_id, store_id)
    return item

