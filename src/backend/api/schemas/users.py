"""
User and role schemas for request/response validation.
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from typing import Optional, List


class UserCreate(BaseModel):
    """User create schema."""
    store_id: int
    email: EmailStr
    display_name: str
    password: Optional[str] = None
    status: str = "active"


class UserUpdate(BaseModel):
    """User update schema."""
    display_name: Optional[str] = None
    email: Optional[EmailStr] = None
    status: Optional[str] = Field(None, pattern="^(active|disabled)$")


class RoleResponse(BaseModel):
    """Role response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    name: str
    created_at: datetime


class UserResponse(BaseModel):
    """User response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    email: str
    display_name: str
    status: str
    created_at: datetime
    updated_at: datetime
    roles: List[RoleResponse] = []


class UserRoleAssign(BaseModel):
    """User role assignment schema."""
    role_ids: List[int] = Field(..., min_length=1)


class RoleCreate(BaseModel):
    """Role create schema."""
    store_id: int
    name: str

