"""
Discount, DiscountTranslation, and DiscountTarget models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Numeric, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class Discount(Base):
    """Discount model."""
    __tablename__ = "discounts"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(20), nullable=False)  # percent/fixed
    value = Column(Numeric(10, 2), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True, index=True)
    start_at = Column(DateTime, nullable=True)
    end_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store", back_populates="discounts")
    translations = relationship("DiscountTranslation", back_populates="discount", cascade="all, delete-orphan")
    targets = relationship("DiscountTarget", back_populates="discount", cascade="all, delete-orphan")


class DiscountTranslation(Base):
    """Discount translation model."""
    __tablename__ = "discount_translations"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    discount_id = Column(Integer, ForeignKey("discounts.id", ondelete="NO ACTION"), nullable=False, index=True)
    language_code = Column(String(10), nullable=False)  # en, fr, zh
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store")
    discount = relationship("Discount", back_populates="translations")
    
    # Unique constraint
    __table_args__ = (
        Index("IX_discount_translations_unique", "discount_id", "language_code", unique=True),
    )


class DiscountTarget(Base):
    """Discount target model for limiting discount scope."""
    __tablename__ = "discount_targets"
    
    id = Column(Integer, primary_key=True, index=True)
    discount_id = Column(Integer, ForeignKey("discounts.id", ondelete="CASCADE"), nullable=False, index=True)
    target_type = Column(String(20), nullable=False)  # product/category/order
    target_id = Column(Integer, nullable=True)  # NULL for order-wide discounts
    
    # Relationships
    discount = relationship("Discount", back_populates="targets")


