"""
Authentication schemas.
"""
from pydantic import BaseModel, Field, field_validator, ConfigDict
import re


class LoginRequest(BaseModel):
    """Login request schema."""
    email: str = Field(..., description="User email address")
    password: str = Field(..., min_length=1)
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Validate email format, allowing .local domains for development."""
        # Basic email pattern that allows .local domains
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError('Invalid email format')
        return v.lower().strip()


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""
    refresh_token: str


class RefreshTokenResponse(BaseModel):
    """Refresh token response schema."""
    access_token: str
    token_type: str = "bearer"


class UserInfo(BaseModel):
    """User information schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    store_id: int
    email: str
    display_name: str
    roles: list[str]


class LoginResponse(BaseModel):
    """Login response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserInfo

