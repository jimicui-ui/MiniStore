"""
FastAPI dependencies for database sessions, authentication, and authorization.
"""
from typing import Generator, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from db.session import get_db
from domain.models.user import User
from utils.security import decode_token
from domain.exceptions import UnauthorizedError, NotFoundError

security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user from JWT token."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = credentials.credentials
    payload = decode_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    
    # Convert to int if it's a string (JWT may encode it as string)
    if isinstance(user_id, str):
        try:
            user_id = int(user_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )
    
    from sqlalchemy.orm import joinedload
    from domain.models.user import user_roles_table, Role
    
    # Query user with roles eagerly loaded
    user = db.query(User).options(joinedload(User.roles)).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    
    if user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled",
        )
    
    # Ensure roles are loaded by accessing the relationship
    # Convert to list to force evaluation
    roles_list = list(user.roles)
    
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current active user (alias for get_current_user)."""
    return current_user


def require_role(role_name: str):
    """Dependency factory to require a specific role."""
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        role_names = [role.name for role in current_user.roles]
        if role_name not in role_names:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires {role_name} role",
            )
        return current_user
    return role_checker


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require Admin role."""
    return require_role("Admin")(current_user)


def require_cashier_or_admin(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> User:
    """Require Cashier or Admin role."""
    from domain.models.user import user_roles_table, Role
    from sqlalchemy.orm import joinedload
    
    # Re-query user with roles to ensure they're loaded
    # This handles cases where roles might not be loaded from the initial query
    user_with_roles = db.query(User).options(joinedload(User.roles)).filter(User.id == current_user.id).first()
    if user_with_roles:
        roles_list = list(user_with_roles.roles)
        role_names = [role.name for role in roles_list]
    else:
        # Fallback: query roles directly from association table
        roles = db.query(Role).join(user_roles_table).filter(
            user_roles_table.c.user_id == current_user.id
        ).all()
        role_names = [role.name for role in roles]
    
    if "Admin" not in role_names and "Cashier" not in role_names:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Requires Cashier or Admin role. User has roles: {role_names}",
        )
    return current_user


