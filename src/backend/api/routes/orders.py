"""
Order management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from api.dependencies import get_db, get_current_user, require_cashier_or_admin
from api.schemas.orders import (
    OrderCreate,
    OrderResponse,
    OrderUpdate,
    OrderListResponse,
    OrderItemCreate,
    OrderItemResponse,
    OrderItemStatusUpdate
)
from domain.services.order_service import OrderService
from domain.models.user import User

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new order."""
    service = OrderService(db)
    
    # Convert Pydantic model to dict for service
    items = [
        {
            "product_id": item.product_id,
            "quantity": item.quantity,
            "options": [
                {
                    "option_id": opt.option_id,
                    "value_id": opt.value_id,
                    "quantity": opt.quantity
                }
                for opt in item.options
            ] if item.options else [],
            "notes": item.notes
        }
        for item in order_data.items
    ]
    
    order = service.create_order(
        store_id=order_data.store_id,
        order_type=order_data.order_type,
        items=items,
        user=current_user,
        table_id=order_data.table_id,
        customer_name=order_data.customer_name,
        customer_phone=order_data.customer_phone,
        customer_email=order_data.customer_email,
        discount_id=order_data.discount_id,
        notes=order_data.notes,
        ignore_store_hours=order_data.ignore_store_hours
    )
    
    return order


@router.get("/", status_code=status.HTTP_200_OK)
async def list_orders(
    store_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    order_type: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List orders with filters and pagination."""
    service = OrderService(db)
    orders, total = service.list_orders(
        store_id=store_id,
        status=status,
        order_type=order_type,
        page=page,
        limit=limit
    )
    
    # Return with pagination metadata
    from api.schemas.common import PaginatedResponse, PaginationMeta
    
    total_pages = (total + limit - 1) // limit if limit > 0 else 0
    pagination = PaginationMeta(
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1
    )
    
    # Convert SQLAlchemy models to Pydantic schemas
    order_responses = [OrderResponse.model_validate(o) for o in orders]
    
    return PaginatedResponse(data=order_responses, pagination=pagination)


@router.get("/{order_id}", response_model=OrderResponse, status_code=status.HTTP_200_OK)
async def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get order details."""
    service = OrderService(db)
    order = service.get_order(order_id)
    return order


@router.put("/{order_id}", response_model=OrderResponse, status_code=status.HTTP_200_OK)
async def update_order(
    order_id: int,
    order_update: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Update order information."""
    service = OrderService(db)
    order = service.update_order(
        order_id=order_id,
        customer_name=order_update.customer_name,
        customer_phone=order_update.customer_phone,
        customer_email=order_update.customer_email,
        notes=order_update.notes
    )
    return order


@router.delete("/{order_id}", response_model=OrderResponse, status_code=status.HTTP_200_OK)
async def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Cancel an order."""
    service = OrderService(db)
    order = service.cancel_order(order_id)
    return order


@router.post("/{order_id}/items", response_model=OrderResponse, status_code=status.HTTP_200_OK)
async def add_order_items(
    order_id: int,
    items: List[OrderItemCreate],
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Add items to an existing order."""
    service = OrderService(db)
    
    items_data = [
        {
            "product_id": item.product_id,
            "quantity": item.quantity,
            "options": [
                {
                    "option_id": opt.option_id,
                    "value_id": opt.value_id,
                    "quantity": opt.quantity
                }
                for opt in item.options
            ] if item.options else [],
            "notes": item.notes
        }
        for item in items
    ]
    
    order = service.add_order_items(order_id, items_data)
    return order


@router.delete("/{order_id}/items/{item_id}", response_model=OrderResponse, status_code=status.HTTP_200_OK)
async def remove_order_item(
    order_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Remove an item from an order."""
    service = OrderService(db)
    order = service.remove_order_item(order_id, item_id)
    return order


@router.put("/{order_id}/items/{item_id}/status", response_model=OrderResponse, status_code=status.HTTP_200_OK)
async def update_item_status(
    order_id: int,
    item_id: int,
    status_update: OrderItemStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update order item status."""
    service = OrderService(db)
    order = service.update_item_status(order_id, item_id, status_update.status)
    return order


@router.get("/{order_id}/items", response_model=List[OrderItemResponse], status_code=status.HTTP_200_OK)
async def get_order_items(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all items in order with their statuses."""
    service = OrderService(db)
    order = service.get_order(order_id)
    return order.items


@router.put("/{order_id}/status", response_model=OrderResponse, status_code=status.HTTP_200_OK)
async def update_order_status(
    order_id: int,
    status_update: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Update order status."""
    from domain.exceptions import BusinessRuleError
    
    service = OrderService(db)
    order = service.get_order(order_id)
    
    new_status = status_update.get("status")
    if not new_status:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="status field is required")
    
    valid_statuses = ["New", "Preparing", "Pending for Bill", "Paid", "Completed", "Cancelled"]
    if new_status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Valid statuses: {valid_statuses}"
        )
    
    # Business rule: Can't change status if already Paid/Completed/Cancelled
    if order.status in ["Paid", "Completed", "Cancelled"]:
        raise BusinessRuleError(f"Cannot change status from {order.status}")
    
    order.status = new_status
    db.commit()
    db.refresh(order)
    return order


@router.get("/{order_id}/status", response_model=List[dict], status_code=status.HTTP_200_OK)
async def get_order_status_history(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get order status history."""
    service = OrderService(db)
    order = service.get_order(order_id)
    
    # Since OrderHistory model doesn't exist, return current status
    # In a real implementation, you would track status changes in a separate table
    history_data = [{
        "status": order.status,
        "created_at": order.updated_at,
        "notes": None
    }]
    
    return history_data

