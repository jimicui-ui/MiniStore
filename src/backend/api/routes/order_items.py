"""
Order item management API routes (separate from orders for RESTful design).
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from api.dependencies import get_db, get_current_user, require_cashier_or_admin
from api.schemas.orders import OrderItemResponse, OrderItemStatusUpdate, OrderItemOptionCreate
from domain.services.order_service import OrderService
from domain.models.order import OrderItem
from domain.models.user import User
from typing import Optional, List

router = APIRouter(prefix="/order-items", tags=["order-items"])


class OrderItemUpdate(BaseModel):
    """Order item update schema (§4.1.4: quantity, options, notes)."""
    quantity: Optional[int] = None
    notes: Optional[str] = None
    options: Optional[List[OrderItemOptionCreate]] = None


@router.get("/{item_id}", response_model=OrderItemResponse, status_code=status.HTTP_200_OK)
async def get_order_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get order item details."""
    item = db.query(OrderItem).filter(OrderItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order item not found")
    return item


@router.put("/{item_id}", response_model=OrderItemResponse, status_code=status.HTTP_200_OK)
async def update_order_item(
    item_id: int,
    item_update: OrderItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Update order item (quantity, options, notes) (§4.1.4)."""
    from domain.exceptions import BusinessRuleError

    item = db.query(OrderItem).filter(OrderItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order item not found")

    order = item.order
    if order.status in ["Paid", "Completed", "Cancelled", "Done"]:
        raise BusinessRuleError(f"Cannot modify item in order with status: {order.status}")

    service = OrderService(db)

    if item_update.quantity is not None:
        if item_update.quantity <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quantity must be greater than 0")
        item.quantity = item_update.quantity
        from decimal import Decimal
        item.line_subtotal = item.unit_price * item.quantity
        service._recalculate_order_totals(order)

    if item_update.notes is not None:
        item.notes = item_update.notes

    if item_update.options is not None:
        service.replace_order_item_options(item, item_update.options)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Remove item from order."""
    item = db.query(OrderItem).filter(OrderItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order item not found")
    
    service = OrderService(db)
    service.remove_order_item(item.order_id, item_id)
    return None


@router.put("/{item_id}/status", response_model=OrderItemResponse, status_code=status.HTTP_200_OK)
async def update_order_item_status(
    item_id: int,
    status_update: OrderItemStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update order item status."""
    item = db.query(OrderItem).filter(OrderItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order item not found")
    
    service = OrderService(db)
    order = service.update_item_status(item.order_id, item_id, status_update.status)
    
    # Return the updated item
    db.refresh(item)
    return item

