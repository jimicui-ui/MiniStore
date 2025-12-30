"""
Payment model.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Index, Text
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class Payment(Base):
    """Payment model."""
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="NO ACTION"), nullable=False, index=True)
    status = Column(String(20), nullable=False, default="unpaid", index=True)  # unpaid/paid/voided/refunded-partial/refunded-full
    method = Column(String(20), nullable=False)  # cash/card/other
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(10), nullable=False, default="USD")
    paid_at = Column(DateTime, nullable=True)
    reference = Column(String(255), nullable=True)
    refund_reason = Column(Text, nullable=True)
    refunded_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="NO ACTION"), nullable=True)
    refunded_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store")
    order = relationship("Order", back_populates="payments")
    refunded_by = relationship("User", foreign_keys=[refunded_by_user_id], back_populates="refunded_payments")


