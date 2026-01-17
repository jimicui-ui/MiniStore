"""
Store service for store management and validation.
"""
from datetime import datetime, time
from datetime import timezone as dt_timezone
from typing import Optional, List
from pytz import timezone as pytz_timezone
from sqlalchemy.orm import Session

from domain.models.store import Store, StoreHours
from domain.exceptions import NotFoundError, ValidationError


class StoreService:
    """Service for store operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_store(self, store_id: int) -> Store:
        """Get store by ID."""
        store = self.db.query(Store).filter(Store.id == store_id).first()
        if not store:
            raise NotFoundError("Store", store_id)
        return store
    
    def update_store(
        self,
        store_id: int,
        name: Optional[str] = None,
        timezone: Optional[str] = None,
        currency: Optional[str] = None,
        tax_rate: Optional[float] = None,
        is_open: Optional[bool] = None,
        address: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        receipt_printer_width: Optional[int] = None
    ) -> Store:
        """Update store settings."""
        store = self.get_store(store_id)
        
        # Update non-nullable fields only if provided
        if name is not None:
            name_str = str(name).strip()
            if not name_str:
                raise ValidationError("Store name cannot be empty")
            store.name = name_str
        if timezone is not None:
            timezone_str = str(timezone).strip()
            if not timezone_str:
                raise ValidationError("Timezone cannot be empty")
            store.timezone = timezone_str
        if currency is not None:
            currency_str = str(currency).strip()
            if not currency_str or len(currency_str) != 3:
                raise ValidationError("Currency must be exactly 3 characters")
            store.currency = currency_str
        if tax_rate is not None:
            if tax_rate < 0 or tax_rate > 1:
                raise ValidationError("Tax rate must be between 0 and 1")
            store.tax_rate = tax_rate
        if is_open is not None:
            store.is_open = bool(is_open)
        if receipt_printer_width is not None:
            if receipt_printer_width < 58 or receipt_printer_width > 112:
                raise ValidationError("Receipt printer width must be between 58 and 112 mm")
            store.receipt_printer_width = receipt_printer_width
        # For nullable fields (address, phone, email), always update them
        # This allows setting them to None to clear the value
        # The API route always passes these fields, so we can safely update them
        store.address = address
        store.phone = phone
        store.email = email
        
        store.updated_at = datetime.now(dt_timezone.utc)
        self.db.commit()
        self.db.refresh(store)
        return store
    
    def get_store_hours(self, store_id: int) -> List[StoreHours]:
        """Get store operating hours."""
        store = self.get_store(store_id)
        hours = self.db.query(StoreHours).filter(
            StoreHours.store_id == store_id
        ).order_by(StoreHours.day_of_week).all()
        return hours
    
    def update_store_hours(
        self,
        store_id: int,
        hours_data: List[dict]
    ) -> List[StoreHours]:
        """Update store operating hours."""
        store = self.get_store(store_id)
        
        # Delete existing hours
        self.db.query(StoreHours).filter(StoreHours.store_id == store_id).delete()
        
        # Create new hours
        new_hours = []
        for hour_data in hours_data:
            store_hour = StoreHours(
                store_id=store_id,
                day_of_week=hour_data["day_of_week"],
                open_time=hour_data.get("open_time"),
                close_time=hour_data.get("close_time"),
                is_closed=hour_data.get("is_closed", False)
            )
            self.db.add(store_hour)
            new_hours.append(store_hour)
        
        self.db.commit()
        return new_hours
    
    def is_store_open(self, store_id: int) -> bool:
        """Check if store is currently open."""
        store = self.get_store(store_id)
        
        # Check is_open flag
        if not store.is_open:
            return False
        
        # Get current time in store timezone
        store_tz = pytz_timezone(store.timezone)
        now = datetime.now(store_tz)
        day_of_week = now.weekday()  # 0=Monday, 6=Sunday
        
        # Get store hours for today
        hours = self.db.query(StoreHours).filter(
            StoreHours.store_id == store_id,
            StoreHours.day_of_week == day_of_week
        ).first()
        
        if not hours or hours.is_closed:
            return False
        
        # Check if current time is within open hours
        if hours.open_time and hours.close_time:
            current_time = now.time()
            return hours.open_time <= current_time <= hours.close_time
        
        return True

