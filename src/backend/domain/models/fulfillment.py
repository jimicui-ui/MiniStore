"""
FulfillmentTask model.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class FulfillmentTask(Base):
    """Fulfillment task model for order preparation workflow."""
    __tablename__ = "fulfillment_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="NO ACTION"), nullable=False, index=True)
    status = Column(String(20), nullable=False, default="new", index=True)  # new/preparing/ready/completed/cancelled
    assigned_to_user_id = Column(Integer, ForeignKey("users.id", ondelete="NO ACTION"), nullable=True, index=True)
    started_at = Column(DateTime, nullable=True)
    ready_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store")
    order = relationship("Order", back_populates="fulfillment_tasks")
    assigned_user = relationship("User", foreign_keys=[assigned_to_user_id], back_populates="fulfillment_tasks")


