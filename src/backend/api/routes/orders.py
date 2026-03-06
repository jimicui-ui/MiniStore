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


@router.post("/", status_code=status.HTTP_201_CREATED)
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
    
    order_response = OrderResponse.model_validate(order)
    return {"data": order_response}


@router.get("/", status_code=status.HTTP_200_OK)
async def list_orders(
    store_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    status_in: Optional[str] = Query(None, description="Comma-separated statuses, e.g. New,Preparing,Pending for Bill"),
    order_type: Optional[str] = Query(None),
    from_date: Optional[str] = Query(None, alias="date_from", description="Start date YYYY-MM-DD (or YYYY-MM-DD 00:00:00); store TZ, start of day"),
    to_date: Optional[str] = Query(None, alias="date_to", description="End date YYYY-MM-DD (or YYYY-MM-DD 23:59:59); store TZ, end of day"),
    search: Optional[str] = Query(None, description="Order number, customer name, phone, or email"),
    assigned_to_user_id: Optional[int] = Query(None, description="BOH: only orders with a fulfillment task assigned to this user (for 'My Orders')"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    include_items: bool = Query(False, description="Include order items (and options) in response"),
    only_with_items_not_ready: bool = Query(False, description="BOH prep queue: only orders that have at least one item not ready for pickup (pending, start_making, item_done)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List orders with filters and pagination."""
    service = OrderService(db)
    orders, total = service.list_orders(
        store_id=store_id,
        status=status,
        status_in=status_in,
        order_type=order_type,
        from_date=from_date,
        to_date=to_date,
        search=search,
        assigned_to_user_id=assigned_to_user_id,
        page=page,
        limit=limit,
        include_items=include_items,
        only_with_items_not_ready=only_with_items_not_ready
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
    
    # Convert SQLAlchemy models to Pydantic schemas (skip any that fail to prevent empty/malformed objects)
    import logging
    logger = logging.getLogger(__name__)
    order_responses = []
    for o in orders:
        try:
            order_responses.append(OrderResponse.model_validate(o))
        except Exception as e:
            logger.error(
                "Order serialization skipped for order id=%s (BOH/frontend may miss this order): %s",
                getattr(o, "id", None),
                e,
                exc_info=True,
            )
    
    return PaginatedResponse(data=order_responses, pagination=pagination)


@router.get("/{order_id}", status_code=status.HTTP_200_OK)
async def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get order details."""
    service = OrderService(db)
    order = service.get_order(order_id)
    order_response = OrderResponse.model_validate(order)
    return {"data": order_response}


@router.put("/{order_id}", status_code=status.HTTP_200_OK)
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
        notes=order_update.notes,
        discount_id=order_update.discount_id
    )
    order_response = OrderResponse.model_validate(order)
    return {"data": order_response}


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


@router.put("/{order_id}/status", status_code=status.HTTP_200_OK)
async def update_order_status(
    order_id: int,
    status_update: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Update order status."""
    service = OrderService(db)
    
    new_status = status_update.get("status")
    if not new_status:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="status field is required")
    
    order = service.update_order_status(order_id, new_status)
    order_response = OrderResponse.model_validate(order)
    return {"data": order_response}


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


@router.post("/{order_id}/payments", status_code=status.HTTP_201_CREATED)
async def create_order_payment(
    order_id: int,
    payment_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Record payment for an order."""
    from domain.services.payment_service import PaymentService
    from api.schemas.payments import PaymentResponse, PaymentCreate
    from pydantic import ValidationError as PydanticValidationError
    
    # Convert dict to PaymentCreate for validation
    try:
        payment_create = PaymentCreate(
            order_id=order_id,
            method=payment_data.get("method"),
            amount=payment_data.get("amount"),
            currency=payment_data.get("currency", "USD"),
            reference=payment_data.get("reference")
        )
    except PydanticValidationError as e:
        # Return 422 for validation errors
        # Convert error details to JSON-serializable format
        error_details = []
        for error in e.errors():
            error_details.append({
                "loc": list(error.get("loc", [])),
                "msg": str(error.get("msg", "")),
                "type": str(error.get("type", ""))
            })
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error_details
        )
    
    service = PaymentService(db)
    payment = service.create_payment(
        order_id=payment_create.order_id,
        method=payment_create.method,
        amount=payment_create.amount,
        currency=payment_create.currency,
        reference=payment_create.reference
    )
    payment_response = PaymentResponse.model_validate(payment)
    return {"data": payment_response}


@router.get("/{order_id}/payments", status_code=status.HTTP_200_OK)
async def get_order_payments(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get payment history for order."""
    from domain.services.payment_service import PaymentService
    from domain.services.order_service import OrderService
    from api.schemas.payments import PaymentResponse
    
    # Validate order exists
    order_service = OrderService(db)
    try:
        order_service.get_order(order_id)
    except:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    
    service = PaymentService(db)
    payments = service.list_payments(order_id=order_id)
    payment_responses = [PaymentResponse.model_validate(p) for p in payments]
    return {"data": payment_responses}

