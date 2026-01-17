"""
User and role schemas for request/response validation.
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator
from datetime import datetime
from typing import Optional, List
import re


class UserCreate(BaseModel):
    """User create schema."""
    store_id: int
    email: str = Field(..., description="User email address")
    display_name: str
    password: Optional[str] = None
    status: str = "active"
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Validate email format, allowing .local domains for development."""
        # Basic email pattern that allows .local domains
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError('Invalid email format')
        return v.lower().strip()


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

