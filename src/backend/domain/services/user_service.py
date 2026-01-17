"""
User service for user management.
"""
from typing import Optional, List
from sqlalchemy.orm import Session

from domain.models.user import User, Role
from domain.exceptions import NotFoundError, ValidationError
from utils.security import get_password_hash


class UserService:
    """Service for user operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_user(self, user_id: int) -> User:
        """Get user by ID."""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundError("User", user_id)
        return user
    
    def list_users(
        self,
        store_id: Optional[int] = None,
        role_id: Optional[int] = None,
        status: Optional[str] = None,
        page: int = 1,
        limit: int = 20
    ) -> tuple[List[User], int]:
        """List users with filters and pagination."""
        from sqlalchemy.orm import joinedload
        
        query = self.db.query(User).options(joinedload(User.roles))
        
        if store_id:
            query = query.filter(User.store_id == store_id)
        if status:
            query = query.filter(User.status == status)
        if role_id:
            query = query.join(User.roles).filter(Role.id == role_id)
        
        total = query.count()
        # MSSQL requires ORDER BY when using OFFSET/LIMIT
        users = query.order_by(User.id).offset((page - 1) * limit).limit(limit).all()
        
        return users, total
    
    def create_user(
        self,
        store_id: int,
        email: str,
        display_name: str,
        password: Optional[str] = None,
        status: str = "active"
    ) -> User:
        """Create a new user."""
        # Check if email already exists for this store
        existing = self.db.query(User).filter(
            User.store_id == store_id,
            User.email == email
        ).first()
        
        if existing:
            raise ValidationError("User with this email already exists")
        
        password_hash = get_password_hash(password) if password else None
        
        user = User(
            store_id=store_id,
            email=email,
            display_name=display_name,
            password_hash=password_hash,
            status=status
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def update_user(
        self,
        user_id: int,
        display_name: Optional[str] = None,
        email: Optional[str] = None,
        status: Optional[str] = None
    ) -> User:
        """Update user."""
        user = self.get_user(user_id)
        
        if display_name is not None:
            user.display_name = display_name
        if email is not None:
            # Check if email already exists for this store
            existing = self.db.query(User).filter(
                User.store_id == user.store_id,
                User.email == email,
                User.id != user_id
            ).first()
            if existing:
                raise ValidationError("User with this email already exists")
            user.email = email
        if status is not None:
            if status not in ["active", "disabled"]:
                raise ValidationError("Status must be 'active' or 'disabled'")
            user.status = status
        
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def delete_user(self, user_id: int) -> None:
        """Delete/disable user."""
        user = self.get_user(user_id)
        user.status = "disabled"
        self.db.commit()
    
    def assign_roles(self, user_id: int, role_ids: List[int]) -> User:
        """Assign roles to user."""
        user = self.get_user(user_id)
        
        roles = self.db.query(Role).filter(
            Role.id.in_(role_ids),
            Role.store_id == user.store_id
        ).all()
        
        if len(roles) != len(role_ids):
            raise ValidationError("One or more roles not found")
        
        user.roles = roles
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def get_user_roles(self, user_id: int) -> List[Role]:
        """Get user's assigned roles."""
        user = self.get_user(user_id)
        return user.roles

