"""
Category service for category management.
"""
from typing import Optional, List
from sqlalchemy.orm import Session

from domain.models.category import Category
from domain.exceptions import NotFoundError, ValidationError


class CategoryService:
    """Service for category operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_category(self, category_id: int, language: Optional[str] = None) -> Category:
        """Get category by ID with optional translation."""
        category = self.db.query(Category).filter(Category.id == category_id).first()
        if not category:
            raise NotFoundError("Category", category_id)
        return category
    
    def list_categories(
        self,
        store_id: int,
        is_active: Optional[bool] = None,
        language: Optional[str] = None
    ) -> List[Category]:
        """List categories with filters."""
        query = self.db.query(Category).filter(Category.store_id == store_id)
        
        if is_active is not None:
            query = query.filter(Category.is_active == is_active)
        
        return query.order_by(Category.sort_order, Category.name).all()
    
    def create_category(
        self,
        store_id: int,
        name: str,
        sort_order: int = 0,
        is_active: bool = True
    ) -> Category:
        """Create a new category."""
        category = Category(
            store_id=store_id,
            name=name,
            sort_order=sort_order,
            is_active=is_active
        )
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category
    
    def update_category(
        self,
        category_id: int,
        name: Optional[str] = None,
        sort_order: Optional[int] = None,
        is_active: Optional[bool] = None
    ) -> Category:
        """Update category."""
        category = self.get_category(category_id)
        
        if name is not None:
            category.name = name
        if sort_order is not None:
            category.sort_order = sort_order
        if is_active is not None:
            category.is_active = is_active
        
        self.db.commit()
        self.db.refresh(category)
        return category
    
    def delete_category(self, category_id: int) -> None:
        """Delete/disable category."""
        category = self.get_category(category_id)
        category.is_active = False
        self.db.commit()

