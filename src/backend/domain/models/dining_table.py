"""
Dining table and QR code models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class DiningTable(Base):
    """Dining table model for dine-in orders."""
    __tablename__ = "dining_tables"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    name_or_number = Column(String(100), nullable=False)
    area = Column(String(100), nullable=True)
    capacity = Column(Integer, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True, index=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store", back_populates="dining_tables")
    qr_codes = relationship("TableQRCode", back_populates="table")
    orders = relationship("Order", back_populates="table")


class TableQRCode(Base):
    """Table QR code model for linking QR codes to tables."""
    __tablename__ = "table_qr_codes"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    table_id = Column(Integer, ForeignKey("dining_tables.id", ondelete="NO ACTION"), nullable=True)
    code = Column(String(100), nullable=False, unique=True, index=True)
    is_active = Column(Boolean, nullable=False, default=True)
    rotates_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store")
    table = relationship("DiningTable", back_populates="qr_codes")


