"""
Store and Store Hours models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime, Time, ForeignKey, Index
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class Store(Base):
    """Store model representing a physical store location."""
    __tablename__ = "stores"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    timezone = Column(String(50), nullable=False, default="UTC")
    currency = Column(String(10), nullable=False, default="USD")
    tax_rate = Column(Numeric(5, 4), nullable=False, default=0.0000)
    is_open = Column(Boolean, nullable=False, default=True)
    default_language = Column(String(10), nullable=False, default="en")
    supported_languages = Column(String)  # JSON array stored as string
    receipt_printer_width = Column(Integer, nullable=True)  # 58, 80, or 112 (mm)
    address = Column(String(500), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    icon_url = Column(String(500), nullable=True)
    logo_url = Column(String(500), nullable=True)
    background_image_url = Column(String(500), nullable=True)
    theme_primary_color = Column(String(7), nullable=True)  # Hex color
    theme_secondary_color = Column(String(7), nullable=True)
    theme_text_color = Column(String(7), nullable=True)
    theme_font_family = Column(String(100), nullable=True)
    theme_font_size = Column(String(20), nullable=True)  # small/medium/large
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store_hours = relationship("StoreHours", back_populates="store", cascade="all, delete-orphan")
    dining_tables = relationship("DiningTable", back_populates="store", cascade="all, delete-orphan")
    users = relationship("User", back_populates="store", cascade="all, delete-orphan")
    roles = relationship("Role", back_populates="store", cascade="all, delete-orphan")
    categories = relationship("Category", back_populates="store", cascade="all, delete-orphan")
    products = relationship("Product", back_populates="store", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="store", cascade="all, delete-orphan")
    discounts = relationship("Discount", back_populates="store", cascade="all, delete-orphan")
    ui_labels = relationship("UILabelTranslation", back_populates="store", cascade="all, delete-orphan")


class StoreHours(Base):
    """Store operating hours model."""
    __tablename__ = "store_hours"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    day_of_week = Column(Integer, nullable=False)  # 0=Monday, 6=Sunday
    open_time = Column(Time, nullable=True)
    close_time = Column(Time, nullable=True)
    is_closed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store", back_populates="store_hours")
    
    # Unique constraint
    __table_args__ = (
        Index("IX_store_hours_unique", "store_id", "day_of_week", unique=True),
    )


