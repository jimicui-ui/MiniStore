"""
Product option service for managing product options/modifiers.
"""
from typing import Optional, List
from sqlalchemy.orm import Session

from domain.models.product import ProductOption, ProductOptionValue
from domain.exceptions import NotFoundError, ValidationError


class ProductOptionService:
    """Service for product option operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_option(
        self,
        store_id: int,
        product_id: int,
        name: str,
        selection_type: str,
        is_required: bool = False,
        min_select: int = 0,
        max_select: Optional[int] = None,
        sort_order: int = 0
    ) -> ProductOption:
        """Create a product option group."""
        if selection_type not in ["single", "multi"]:
            raise ValidationError("Selection type must be 'single' or 'multi'")
        
        if selection_type == "single" and min_select > 1:
            raise ValidationError("Single selection cannot have min_select > 1")
        
        option = ProductOption(
            store_id=store_id,
            product_id=product_id,
            name=name,
            selection_type=selection_type,
            is_required=is_required,
            min_select=min_select,
            max_select=max_select,
            sort_order=sort_order
        )
        self.db.add(option)
        self.db.commit()
        self.db.refresh(option)
        return option
    
    def update_option(
        self,
        option_id: int,
        name: Optional[str] = None,
        selection_type: Optional[str] = None,
        is_required: Optional[bool] = None,
        min_select: Optional[int] = None,
        max_select: Optional[int] = None,
        sort_order: Optional[int] = None
    ) -> ProductOption:
        """Update product option."""
        option = self.db.query(ProductOption).filter(ProductOption.id == option_id).first()
        if not option:
            raise NotFoundError("ProductOption", option_id)
        
        if name is not None:
            option.name = name
        if selection_type is not None:
            if selection_type not in ["single", "multi"]:
                raise ValidationError("Selection type must be 'single' or 'multi'")
            option.selection_type = selection_type
        if is_required is not None:
            option.is_required = is_required
        if min_select is not None:
            option.min_select = min_select
        if max_select is not None:
            option.max_select = max_select
        if sort_order is not None:
            option.sort_order = sort_order
        
        self.db.commit()
        self.db.refresh(option)
        return option
    
    def delete_option(self, option_id: int) -> None:
        """Delete product option."""
        option = self.db.query(ProductOption).filter(ProductOption.id == option_id).first()
        if not option:
            raise NotFoundError("ProductOption", option_id)
        
        self.db.delete(option)
        self.db.commit()
    
    def create_option_value(
        self,
        store_id: int,
        option_id: int,
        name: str,
        price_delta: float = 0.0,
        is_active: bool = True,
        sort_order: int = 0
    ) -> ProductOptionValue:
        """Add option value to an option group."""
        option = self.db.query(ProductOption).filter(ProductOption.id == option_id).first()
        if not option:
            raise NotFoundError("ProductOption", option_id)
        
        value = ProductOptionValue(
            store_id=store_id,
            option_id=option_id,
            name=name,
            price_delta=price_delta,
            is_active=is_active,
            sort_order=sort_order
        )
        self.db.add(value)
        self.db.commit()
        self.db.refresh(value)
        return value
    
    def update_option_value(
        self,
        value_id: int,
        name: Optional[str] = None,
        price_delta: Optional[float] = None,
        is_active: Optional[bool] = None,
        sort_order: Optional[int] = None
    ) -> ProductOptionValue:
        """Update option value."""
        value = self.db.query(ProductOptionValue).filter(ProductOptionValue.id == value_id).first()
        if not value:
            raise NotFoundError("ProductOptionValue", value_id)
        
        if name is not None:
            value.name = name
        if price_delta is not None:
            value.price_delta = price_delta
        if is_active is not None:
            value.is_active = is_active
        if sort_order is not None:
            value.sort_order = sort_order
        
        self.db.commit()
        self.db.refresh(value)
        return value
    
    def delete_option_value(self, value_id: int) -> None:
        """Delete option value."""
        value = self.db.query(ProductOptionValue).filter(ProductOptionValue.id == value_id).first()
        if not value:
            raise NotFoundError("ProductOptionValue", value_id)
        
        self.db.delete(value)
        self.db.commit()

