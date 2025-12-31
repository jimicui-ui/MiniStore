"""
Payment processing API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from api.dependencies import get_db, get_current_user, require_cashier_or_admin
from api.schemas.payments import (
    PaymentCreate,
    PaymentResponse,
    RefundRequest,
    VoidRequest
)
from domain.services.payment_service import PaymentService
from domain.models.user import User

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment(
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Create a payment record."""
    service = PaymentService(db)
    payment = service.create_payment(
        order_id=payment_data.order_id,
        method=payment_data.method,
        amount=payment_data.amount,
        currency=payment_data.currency,
        reference=payment_data.reference
    )
    return payment


@router.post("/orders/{order_id}/payments", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_order_payment(
    order_id: int,
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Record payment for an order."""
    service = PaymentService(db)
    payment = service.create_payment(
        order_id=order_id,
        method=payment_data.method,
        amount=payment_data.amount,
        currency=payment_data.currency,
        reference=payment_data.reference
    )
    return payment


@router.get("/orders/{order_id}/payments", response_model=List[PaymentResponse], status_code=status.HTTP_200_OK)
async def get_order_payments(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get payment history for order."""
    service = PaymentService(db)
    payments = service.list_payments(order_id=order_id)
    return payments


@router.get("/", response_model=List[PaymentResponse], status_code=status.HTTP_200_OK)
async def list_payments(
    order_id: Optional[int] = Query(None),
    store_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List payments with filters."""
    service = PaymentService(db)
    payments = service.list_payments(
        order_id=order_id,
        store_id=store_id,
        status=status
    )
    return payments


@router.get("/{payment_id}", response_model=PaymentResponse, status_code=status.HTTP_200_OK)
async def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get payment details."""
    service = PaymentService(db)
    payment = service.get_payment(payment_id)
    return payment


@router.put("/{payment_id}", response_model=PaymentResponse, status_code=status.HTTP_200_OK)
async def update_payment(
    payment_id: int,
    payment_update: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Update payment (void, refund status)."""
    from api.schemas.payments import PaymentUpdate
    from domain.exceptions import ValidationError
    from pydantic import ValidationError as PydanticValidationError
    
    try:
        update_data = PaymentUpdate(**payment_update)
    except PydanticValidationError as e:
        # Return 422 for validation errors (e.g., invalid status value)
        error_details = e.errors()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=error_details
        )
    
    service = PaymentService(db)
    payment = service.get_payment(payment_id)
    
    # Only allow updating reference for paid payments
    # Status changes should use dedicated refund/void endpoints
    if update_data.reference is not None:
        payment.reference = update_data.reference
    
    if update_data.status:
        # Status updates should go through proper refund/void endpoints
        raise ValidationError("Use /refund or /void endpoints to change payment status")
    
    db.commit()
    db.refresh(payment)
    return payment


@router.post("/{payment_id}/refund", response_model=PaymentResponse, status_code=status.HTTP_200_OK)
async def refund_payment(
    payment_id: int,
    refund_data: RefundRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Process refund for a payment."""
    service = PaymentService(db)
    payment = service.process_refund(
        payment_id=payment_id,
        amount=refund_data.amount,
        reason=refund_data.reason,
        user_id=current_user.id
    )
    return payment


@router.post("/{payment_id}/void", response_model=PaymentResponse, status_code=status.HTTP_200_OK)
async def void_payment(
    payment_id: int,
    void_data: VoidRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_cashier_or_admin)
):
    """Void an unpaid payment."""
    service = PaymentService(db)
    payment = service.void_payment(
        payment_id=payment_id,
        reason=void_data.reason,
        user_id=current_user.id
    )
    return payment

