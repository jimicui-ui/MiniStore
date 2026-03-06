"""
Fulfillment schemas for request/response validation.
"""
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class AssignedUserResponse(BaseModel):
    """Assignee summary for BOH display (id and display name)."""
    id: int
    display_name: str


class FulfillmentTaskResponse(BaseModel):
    """Fulfillment task response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    order_id: int
    status: str
    assigned_to_user_id: Optional[int]
    assigned_user: Optional[AssignedUserResponse] = None
    started_at: Optional[datetime]
    ready_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

