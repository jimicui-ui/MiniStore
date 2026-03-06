"""
Order, OrderItem, and OrderItemOption models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Index, Text
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class Order(Base):
    """Order model."""
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    order_number = Column(String(50), nullable=False, unique=True, index=True)
    source = Column(String(20), nullable=False)  # customer/cashier
    order_type = Column(String(20), nullable=False)  # pickup/takeaway/dine-in/walk-in
    status = Column(String(20), nullable=False, default="New", index=True)  # New, Preparing, Pending for Bill, Paid, Completed, Cancelled
    table_id = Column(Integer, ForeignKey("dining_tables.id", ondelete="NO ACTION"), nullable=True)
    customer_name = Column(String(255), nullable=True)
    customer_phone = Column(String(50), nullable=True)
    customer_email = Column(String(255), nullable=True)
    notes = Column(Text, nullable=True)
    discount_id = Column(Integer, ForeignKey("discounts.id", ondelete="NO ACTION"), nullable=True, index=True)
    subtotal_amount = Column(Numeric(10, 2), nullable=False)
    discount_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    tax_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    total_amount = Column(Numeric(10, 2), nullable=False)
    promised_ready_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow, index=True)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store", back_populates="orders")
    table = relationship("DiningTable", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="order", cascade="all, delete-orphan")
    fulfillment_tasks = relationship("FulfillmentTask", back_populates="order", cascade="all, delete-orphan")
    backofhouse_movements = relationship("BackOfHouseMovement", back_populates="order")


class OrderItem(Base):
    """Order item model."""
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="NO ACTION"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="NO ACTION"), nullable=False, index=True)
    product_name_snapshot = Column(String(255), nullable=False)
    product_description_snapshot = Column(Text, nullable=True)
    unit_price = Column(Numeric(10, 2), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    line_subtotal = Column(Numeric(10, 2), nullable=False)
    line_discount = Column(Numeric(10, 2), nullable=False, default=0.00)
    line_tax = Column(Numeric(10, 2), nullable=False, default=0.00)
    line_total = Column(Numeric(10, 2), nullable=False)
    notes = Column(Text, nullable=True)
    prep_station = Column(String(100), nullable=True)  # e.g., kitchen/bar
    status = Column(String(20), nullable=False, default="pending", index=True)  # pending/start_making/item_done/ready_for_pickup/done
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    ready_at = Column(DateTime, nullable=True)
    
    # Relationships
    store = relationship("Store")
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")
    options = relationship("OrderItemOption", back_populates="order_item", cascade="all, delete-orphan")


class OrderItemOption(Base):
    """Order item option model for selected modifiers."""
    __tablename__ = "order_item_options"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    order_item_id = Column(Integer, ForeignKey("order_items.id", ondelete="NO ACTION"), nullable=False, index=True)
    option_name_snapshot = Column(String(255), nullable=False)
    value_name_snapshot = Column(String(255), nullable=False)
    price_delta = Column(Numeric(10, 2), nullable=False, default=0.00)
    quantity = Column(Integer, nullable=True)
    
    # Relationships
    store = relationship("Store")
    order_item = relationship("OrderItem", back_populates="options")


