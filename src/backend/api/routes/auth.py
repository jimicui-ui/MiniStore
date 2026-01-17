"""
Authentication API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.dependencies import get_db, get_current_user
from api.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    UserInfo
)
from domain.services.auth_service import AuthService
from domain.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse, status_code=status.HTTP_200_OK)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """User login endpoint."""
    service = AuthService(db)
    result = service.login(login_data.email, login_data.password)
    return result


@router.post("/refresh", response_model=RefreshTokenResponse, status_code=status.HTTP_200_OK)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """Refresh access token endpoint."""
    service = AuthService(db)
    result = service.refresh_access_token(refresh_data.refresh_token)
    return result


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    current_user: User = Depends(get_current_user)
):
    """User logout endpoint (client should discard token)."""
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserInfo, status_code=status.HTTP_200_OK)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current authenticated user information."""
    return {
        "id": current_user.id,
        "store_id": current_user.store_id,
        "email": current_user.email,
        "display_name": current_user.display_name,
        "roles": [role.name for role in current_user.roles]
    }


@router.get("/roles", status_code=status.HTTP_200_OK)
async def get_user_roles(
    current_user: User = Depends(get_current_user)
):
    """Get current user's roles and permissions."""
    return {
        "roles": [{"id": role.id, "name": role.name} for role in current_user.roles]
    }

