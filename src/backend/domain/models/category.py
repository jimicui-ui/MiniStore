"""
Category and CategoryTranslation models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class Category(Base):
    """Category model for product organization."""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    sort_order = Column(Integer, nullable=False, default=0, index=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store", back_populates="categories")
    translations = relationship("CategoryTranslation", back_populates="category", cascade="all, delete-orphan")
    products = relationship("Product", back_populates="category")


class CategoryTranslation(Base):
    """Category translation model for multi-language support."""
    __tablename__ = "category_translations"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="NO ACTION"), nullable=False, index=True)
    language_code = Column(String(10), nullable=False, index=True)  # en, fr, zh
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store")
    category = relationship("Category", back_populates="translations")
    
    # Unique constraint
    __table_args__ = (
        Index("IX_category_translations_unique", "category_id", "language_code", unique=True),
    )


