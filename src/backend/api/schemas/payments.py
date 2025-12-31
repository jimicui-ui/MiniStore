"""
Payment schemas for request/response validation.
"""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from decimal import Decimal
from typing import Optional


class PaymentCreate(BaseModel):
    """Payment create schema."""
    order_id: int
    method: str = Field(..., pattern="^(cash|card|other)$")
    amount: Decimal = Field(..., gt=0)
    currency: str = "USD"
    reference: Optional[str] = None


class PaymentUpdate(BaseModel):
    """Payment update schema."""
    status: Optional[str] = Field(None, pattern="^(paid|unpaid|refunded-full|refunded-partial|voided)$")
    reference: Optional[str] = None


class RefundRequest(BaseModel):
    """Refund request schema."""
    amount: Decimal = Field(..., gt=0)
    reason: str = Field(..., min_length=1)


class VoidRequest(BaseModel):
    """Void request schema."""
    reason: str = Field(..., min_length=1)


class PaymentResponse(BaseModel):
    """Payment response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    order_id: int
    status: str
    method: str
    amount: Decimal
    currency: str
    reference: Optional[str]
    paid_at: Optional[datetime]
    refund_reason: Optional[str]
    refunded_by_user_id: Optional[int]
    refunded_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
