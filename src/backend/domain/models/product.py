"""
Product, ProductTranslation, ProductOption, and related models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Numeric, DateTime, ForeignKey, Index, Text
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class Product(Base):
    """Product model."""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="NO ACTION"), nullable=True, index=True)
    sku = Column(String(100), nullable=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)  # NVARCHAR(MAX) in MSSQL, TEXT in MySQL
    base_price = Column(Numeric(10, 2), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    image_url = Column(String(500), nullable=False)  # Required for customer-facing
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store", back_populates="products")
    category = relationship("Category", back_populates="products")
    translations = relationship("ProductTranslation", back_populates="product", cascade="all, delete-orphan")
    options = relationship("ProductOption", back_populates="product", cascade="all, delete-orphan")
    order_items = relationship("OrderItem", back_populates="product")
    inventory_item = relationship("InventoryItem", back_populates="product", uselist=False)
    inventory_movements = relationship("InventoryMovement", back_populates="product")


class ProductTranslation(Base):
    """Product translation model."""
    __tablename__ = "product_translations"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="NO ACTION"), nullable=False, index=True)
    language_code = Column(String(10), nullable=False, index=True)  # en, fr, zh
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store")
    product = relationship("Product", back_populates="translations")
    
    # Unique constraint
    __table_args__ = (
        Index("IX_product_translations_unique", "product_id", "language_code", unique=True),
    )


class ProductOption(Base):
    """Product option/modifier group model."""
    __tablename__ = "product_options"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="NO ACTION"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    selection_type = Column(String(20), nullable=False)  # single/multi
    is_required = Column(Boolean, nullable=False, default=False)
    min_select = Column(Integer, nullable=False, default=0)
    max_select = Column(Integer, nullable=True)
    sort_order = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store")
    product = relationship("Product", back_populates="options")
    translations = relationship("ProductOptionTranslation", back_populates="option", cascade="all, delete-orphan")
    values = relationship("ProductOptionValue", back_populates="option", cascade="all, delete-orphan")


class ProductOptionTranslation(Base):
    """Product option translation model."""
    __tablename__ = "product_option_translations"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    option_id = Column(Integer, ForeignKey("product_options.id", ondelete="NO ACTION"), nullable=False, index=True)
    language_code = Column(String(10), nullable=False)  # en, fr, zh
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store")
    option = relationship("ProductOption", back_populates="translations")
    
    # Unique constraint
    __table_args__ = (
        Index("IX_product_option_translations_unique", "option_id", "language_code", unique=True),
    )


class ProductOptionValue(Base):
    """Product option value/modifier choice model."""
    __tablename__ = "product_option_values"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    option_id = Column(Integer, ForeignKey("product_options.id", ondelete="NO ACTION"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    price_delta = Column(Numeric(10, 2), nullable=False, default=0.00)
    is_active = Column(Boolean, nullable=False, default=True)
    sort_order = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store")
    option = relationship("ProductOption", back_populates="values")
    translations = relationship("ProductOptionValueTranslation", back_populates="value", cascade="all, delete-orphan")


class ProductOptionValueTranslation(Base):
    """Product option value translation model."""
    __tablename__ = "product_option_value_translations"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    value_id = Column(Integer, ForeignKey("product_option_values.id", ondelete="NO ACTION"), nullable=False, index=True)
    language_code = Column(String(10), nullable=False)  # en, fr, zh
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store")
    value = relationship("ProductOptionValue", back_populates="translations")
    
    # Unique constraint
    __table_args__ = (
        Index("IX_product_option_value_translations_unique", "value_id", "language_code", unique=True),
    )


