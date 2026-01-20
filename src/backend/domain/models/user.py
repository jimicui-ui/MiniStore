"""
User, Role, and UserRole models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Table, Index
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


# Association table for many-to-many relationship
user_roles_table = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True),
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="NO ACTION"), primary_key=True, index=True),
)


class User(Base):
    """User model for authentication and authorization."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    email = Column(String(255), nullable=False, index=True)
    display_name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=True)  # For local auth
    status = Column(String(20), nullable=False, default="active")  # active/disabled
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store", back_populates="users")
    roles = relationship("Role", secondary=user_roles_table, back_populates="users")
    refunded_payments = relationship("Payment", foreign_keys="Payment.refunded_by_user_id", back_populates="refunded_by")
    fulfillment_tasks = relationship("FulfillmentTask", back_populates="assigned_user")
    backofhouse_movements = relationship("BackOfHouseMovement", back_populates="created_by_user")
    audit_logs = relationship("AuditLog", back_populates="actor_user")
    
    # Unique constraint
    __table_args__ = (
        Index("IX_users_store_email_unique", "store_id", "email", unique=True),
    )


class Role(Base):
    """Role model for RBAC."""
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(50), nullable=False)  # Admin, Cashier, BackOfHouseStaff
    created_at = Column(DateTime, nullable=False, default=utcnow)
    
    # Relationships
    store = relationship("Store", back_populates="roles")
    users = relationship("User", secondary=user_roles_table, back_populates="roles")
    
    # Unique constraint
    __table_args__ = (
        Index("IX_roles_store_name_unique", "store_id", "name", unique=True),
    )


# UserRole is represented by user_roles_table for many-to-many relationship
# If you need a model class, you can query user_roles_table directly or use the relationship


