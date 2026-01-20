"""
Discount service for discount management and validation.
"""
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, List
from sqlalchemy.orm import Session

from domain.models.discount import Discount, DiscountTarget
from domain.exceptions import ValidationError, NotFoundError


class DiscountService:
    """Service for discount operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_discount(
        self,
        store_id: int,
        name: str,
        type: str,
        value: Decimal,
        is_active: bool = True,
        start_at: Optional[datetime] = None,
        end_at: Optional[datetime] = None,
        targets: Optional[List[dict]] = None
    ) -> Discount:
        """Create a new discount."""
        if type not in ["percent", "fixed"]:
            raise ValidationError("Discount type must be 'percent' or 'fixed'")
        
        if value <= 0:
            raise ValidationError("Discount value must be greater than 0")
        
        if type == "percent" and value > 100:
            raise ValidationError("Percentage discount cannot exceed 100%")
        
        discount = Discount(
            store_id=store_id,
            name=name,
            type=type,
            value=value,
            is_active=is_active,
            start_at=start_at,
            end_at=end_at
        )
        self.db.add(discount)
        self.db.flush()
        
        # Create discount targets if provided
        if targets:
            for target in targets:
                discount_target = DiscountTarget(
                    discount_id=discount.id,
                    target_type=target.get("target_type"),
                    target_id=target.get("target_id")
                )
                self.db.add(discount_target)
        
        self.db.commit()
        self.db.refresh(discount)
        return discount
    
    def get_discount(self, discount_id: int) -> Discount:
        """Get discount by ID."""
        discount = self.db.query(Discount).filter(Discount.id == discount_id).first()
        if not discount:
            raise NotFoundError("Discount", discount_id)
        return discount
    
    def list_discounts(
        self,
        store_id: Optional[int] = None,
        is_active: Optional[bool] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None
    ) -> List[Discount]:
        """List discounts with filters. from_date/to_date (YYYY-MM-DD): include discounts overlapping the range."""
        from datetime import time
        from sqlalchemy import or_

        query = self.db.query(Discount)

        if store_id:
            query = query.filter(Discount.store_id == store_id)
        if is_active is not None:
            query = query.filter(Discount.is_active == is_active)
        if from_date:
            try:
                d = datetime.strptime(from_date, "%Y-%m-%d").date()
                query = query.filter(or_(Discount.end_at.is_(None), Discount.end_at >= datetime.combine(d, time.min)))
            except ValueError:
                pass
        if to_date:
            try:
                d = datetime.strptime(to_date, "%Y-%m-%d").date()
                query = query.filter(or_(Discount.start_at.is_(None), Discount.start_at <= datetime.combine(d, time.max)))
            except ValueError:
                pass

        return query.order_by(Discount.created_at.desc()).all()
    
    def update_discount(
        self,
        discount_id: int,
        name: Optional[str] = None,
        type: Optional[str] = None,
        value: Optional[Decimal] = None,
        is_active: Optional[bool] = None,
        start_at: Optional[datetime] = None,
        end_at: Optional[datetime] = None
    ) -> Discount:
        """Update discount."""
        discount = self.get_discount(discount_id)
        
        if name is not None:
            discount.name = name
        if type is not None:
            if type not in ["percent", "fixed"]:
                raise ValidationError("Discount type must be 'percent' or 'fixed'")
            discount.type = type
        if value is not None:
            if value <= 0:
                raise ValidationError("Discount value must be greater than 0")
            if discount.type == "percent" and value > 100:
                raise ValidationError("Percentage discount cannot exceed 100%")
            discount.value = value
        if is_active is not None:
            discount.is_active = is_active
        if start_at is not None:
            discount.start_at = start_at
        if end_at is not None:
            discount.end_at = end_at
        
        self.db.commit()
        self.db.refresh(discount)
        return discount
    
    def delete_discount(self, discount_id: int) -> None:
        """Delete/disable discount."""
        discount = self.get_discount(discount_id)
        discount.is_active = False
        self.db.commit()
    
    def validate_discount(
        self,
        discount_id: int,
        product_ids: List[int],
        store_id: int
    ) -> Discount:
        """
        Validate discount eligibility.
        This is used by OrderService but exposed here for reuse.
        """
        discount = self.db.query(Discount).filter(
            Discount.id == discount_id,
            Discount.store_id == store_id
        ).first()
        
        if not discount:
            raise NotFoundError("Discount", discount_id)
        
        # Check active status
        if not discount.is_active:
            raise ValidationError("Discount is inactive")
        
        # Check date range
        now = datetime.now(timezone.utc)
        # Normalize datetimes to timezone-aware (UTC) for comparison
        if discount.start_at:
            start_at = discount.start_at
            if start_at.tzinfo is None:
                # If naive, assume UTC
                start_at = start_at.replace(tzinfo=timezone.utc)
            if now < start_at:
                raise ValidationError("Discount has not started yet")
        if discount.end_at:
            end_at = discount.end_at
            if end_at.tzinfo is None:
                # If naive, assume UTC
                end_at = end_at.replace(tzinfo=timezone.utc)
            if now > end_at:
                raise ValidationError("Discount has expired")
        
        # Check value
        if discount.value <= 0:
            raise ValidationError("Discount value must be greater than 0")
        
        # Check scope (if discount_targets defined)
        if discount.targets:
            # Check if discount applies to any product in order
            discount_applies = False
            for target in discount.targets:
                if target.target_type == "order":
                    discount_applies = True
                    break
                elif target.target_type == "product" and target.target_id in product_ids:
                    discount_applies = True
                    break
                # Note: Category check would require additional query
            
            if not discount_applies:
                raise ValidationError("Discount does not apply to products in this order")
        
        return discount
    
    def calculate_discount_amount(
        self,
        discount: Discount,
        subtotal: Decimal
    ) -> Decimal:
        """Calculate discount amount based on discount type."""
        if discount.type == "percent":
            discount_amount = subtotal * (discount.value / Decimal("100.00"))
        else:
            discount_amount = discount.value
        
        # Ensure discount doesn't exceed subtotal
        if discount_amount > subtotal:
            discount_amount = subtotal
        
        return round(discount_amount, 2)

