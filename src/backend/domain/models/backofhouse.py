"""
BackOfHouseItem and BackOfHouseMovement models (stock/fulfillment tracking).
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class BackOfHouseItem(Base):
    """Back-of-house item model for stock tracking."""
    __tablename__ = "boh_items"

    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="NO ACTION"), nullable=False, index=True)
    on_hand_qty = Column(Integer, nullable=False, default=0)
    reserved_qty = Column(Integer, nullable=False, default=0)
    reorder_level = Column(Integer, nullable=True)

    # Relationships
    store = relationship("Store")
    product = relationship("Product", back_populates="backofhouse_item")

    # Unique constraint
    __table_args__ = (
        Index("IX_boh_items_store_product", "store_id", "product_id", unique=True),
    )


class BackOfHouseMovement(Base):
    """Back-of-house movement model for audit trail."""
    __tablename__ = "boh_movements"

    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="NO ACTION"), nullable=False, index=True)
    type = Column(String(20), nullable=False)  # adjustment/sale/restock
    quantity_delta = Column(Integer, nullable=False)
    reason = Column(String(500), nullable=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="NO ACTION"), nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow, index=True)
    created_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="NO ACTION"), nullable=True)

    # Relationships
    store = relationship("Store")
    product = relationship("Product", back_populates="backofhouse_movements")
    order = relationship("Order", back_populates="backofhouse_movements")
    created_by_user = relationship("User", foreign_keys=[created_by_user_id], back_populates="backofhouse_movements")
