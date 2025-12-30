"""
User and role management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.users import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserRoleAssign,
    RoleCreate,
    RoleResponse
)
from domain.services.user_service import UserService
from domain.models.user import User, Role
from domain.exceptions import NotFoundError

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/", status_code=status.HTTP_200_OK)
async def list_users(
    store_id: Optional[int] = Query(None),
    role_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List all users with filters."""
    service = UserService(db)
    users, total = service.list_users(
        store_id=store_id,
        role_id=role_id,
        status=status,
        page=page,
        limit=limit
    )
    
    # Return with pagination metadata
    from api.schemas.common import PaginatedResponse, PaginationMeta
    
    total_pages = (total + limit - 1) // limit if limit > 0 else 0
    pagination = PaginationMeta(
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1
    )
    
    # Convert SQLAlchemy models to Pydantic schemas
    user_responses = [UserResponse.model_validate(u) for u in users]
    
    return PaginatedResponse(data=user_responses, pagination=pagination)


@router.get("/roles", response_model=List[RoleResponse], status_code=status.HTTP_200_OK)
async def list_roles(
    store_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List all roles."""
    roles = db.query(Role).filter(Role.store_id == store_id).all()
    # Convert SQLAlchemy models to Pydantic schemas
    role_responses = [RoleResponse.model_validate(r) for r in roles]
    return role_responses


@router.post("/roles", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
async def create_role(
    role_data: RoleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create new role."""
    # Check if role already exists
    existing = db.query(Role).filter(
        Role.store_id == role_data.store_id,
        Role.name == role_data.name
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Role with this name already exists"
        )
    
    role = Role(
        store_id=role_data.store_id,
        name=role_data.name
    )
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


@router.put("/roles/{role_id}", response_model=RoleResponse, status_code=status.HTTP_200_OK)
async def update_role(
    role_id: int,
    role_update: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update role."""
    from domain.exceptions import NotFoundError
    
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise NotFoundError("Role", role_id)
    
    if "name" in role_update:
        # Check if name already exists for this store
        existing = db.query(Role).filter(
            Role.store_id == role.store_id,
            Role.name == role_update["name"],
            Role.id != role_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Role with this name already exists"
            )
        role.name = role_update["name"]
    
    db.commit()
    db.refresh(role)
    return role


@router.delete("/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete role."""
    from domain.exceptions import NotFoundError
    
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise NotFoundError("Role", role_id)
    
    db.delete(role)
    db.commit()
    return None


@router.get("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get user details."""
    service = UserService(db)
    user = service.get_user(user_id)
    return user


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create new user."""
    service = UserService(db)
    user = service.create_user(
        store_id=user_data.store_id,
        email=user_data.email,
        display_name=user_data.display_name,
        password=user_data.password,
        status=user_data.status
    )
    return user


@router.put("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update user."""
    service = UserService(db)
    user = service.update_user(
        user_id=user_id,
        display_name=user_update.display_name,
        email=user_update.email,
        status=user_update.status
    )
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete/disable user."""
    service = UserService(db)
    service.delete_user(user_id)
    return None


@router.get("/{user_id}/roles", response_model=List[RoleResponse], status_code=status.HTTP_200_OK)
async def get_user_roles(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get user's assigned roles."""
    service = UserService(db)
    roles = service.get_user_roles(user_id)
    return roles


@router.put("/{user_id}/roles", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def assign_user_roles(
    user_id: int,
    role_assign: UserRoleAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Assign/update user roles."""
    service = UserService(db)
    user = service.assign_roles(user_id, role_assign.role_ids)
    return user


@router.get("/roles", response_model=List[RoleResponse], status_code=status.HTTP_200_OK)
async def list_roles(
    store_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List all roles."""
    roles = db.query(Role).filter(Role.store_id == store_id).all()
    # Convert SQLAlchemy models to Pydantic schemas
    role_responses = [RoleResponse.model_validate(r) for r in roles]
    return role_responses


@router.post("/roles", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
async def create_role(
    role_data: RoleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create new role."""
    # Check if role already exists
    existing = db.query(Role).filter(
        Role.store_id == role_data.store_id,
        Role.name == role_data.name
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Role with this name already exists"
        )
    
    role = Role(
        store_id=role_data.store_id,
        name=role_data.name
    )
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


@router.put("/roles/{role_id}", response_model=RoleResponse, status_code=status.HTTP_200_OK)
async def update_role(
    role_id: int,
    role_update: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update role."""
    from domain.exceptions import NotFoundError
    
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise NotFoundError("Role", role_id)
    
    if "name" in role_update:
        # Check if name already exists for this store
        existing = db.query(Role).filter(
            Role.store_id == role.store_id,
            Role.name == role_update["name"],
            Role.id != role_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Role with this name already exists"
            )
        role.name = role_update["name"]
    
    db.commit()
    db.refresh(role)
    return role

