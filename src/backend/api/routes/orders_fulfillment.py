"""
Fulfillment endpoints under orders prefix for API compatibility.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from api.dependencies import get_db, get_current_user
from api.schemas.fulfillment import FulfillmentTaskResponse
from domain.services.fulfillment_service import FulfillmentService
from domain.models.user import User

router = APIRouter(prefix="/orders", tags=["fulfillment"])


@router.post("/{order_id}/fulfillment/start", response_model=FulfillmentTaskResponse, status_code=status.HTTP_200_OK)
async def start_fulfillment(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mark order as working (start preparing, auto-assign to current user, order status → Preparing)."""
    service = FulfillmentService(db)
    task = service.start_fulfillment(order_id, current_user.id)
    return task

