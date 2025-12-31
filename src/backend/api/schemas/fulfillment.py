"""
Fulfillment schemas for request/response validation.
"""
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class FulfillmentTaskResponse(BaseModel):
    """Fulfillment task response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    order_id: int
    status: str
    assigned_to_user_id: Optional[int]
    started_at: Optional[datetime]
    ready_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

