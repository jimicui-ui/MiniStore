"""
Authentication service for user login and token management.
"""
from typing import Optional
from sqlalchemy.orm import Session
from datetime import timedelta

from domain.models.user import User
from domain.exceptions import ValidationError, UnauthorizedError
from utils.security import verify_password, create_access_token, create_refresh_token
from config import settings


class AuthService:
    """Service for authentication operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password."""
        user = self.db.query(User).filter(User.email == email).first()
        
        if not user:
            return None
        
        if user.status != "active":
            raise ValidationError("User account is disabled")
        
        if not user.password_hash:
            raise ValidationError("Password not set for this user")
        
        if not verify_password(password, user.password_hash):
            return None
        
        return user
    
    def login(self, email: str, password: str) -> dict:
        """Login user and return tokens."""
        user = self.authenticate_user(email, password)
        
        if not user:
            raise UnauthorizedError("Invalid email or password")
        
        # Create tokens (ensure user.id is converted to string for JWT compatibility)
        access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
        refresh_token = create_refresh_token(data={"sub": str(user.id), "email": user.email})
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "store_id": user.store_id,
                "email": user.email,
                "display_name": user.display_name,
                "roles": [role.name for role in user.roles]
            }
        }
    
    def refresh_access_token(self, refresh_token: str) -> dict:
        """Refresh access token using refresh token."""
        from utils.security import decode_token
        
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise UnauthorizedError("Invalid refresh token")
        
        user_id = payload.get("sub")
        # Convert to int if it's a string (JWT may encode it as string)
        if isinstance(user_id, str):
            user_id = int(user_id)
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user or user.status != "active":
            raise UnauthorizedError("User not found or inactive")
        
        access_token = create_access_token(data={"sub": user.id, "email": user.email})
        
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }


