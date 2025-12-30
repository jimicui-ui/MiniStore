"""
AuditLog model.
"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, Integer, String, DateTime, ForeignKey, Index, Text
from sqlalchemy.dialects import sqlite
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class AuditLog(Base):
    """Audit log model for tracking system changes."""
    __tablename__ = "audit_logs"
    
    id = Column(BigInteger().with_variant(sqlite.INTEGER(), "sqlite"), primary_key=True, index=True, autoincrement=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    actor_user_id = Column(Integer, ForeignKey("users.id", ondelete="NO ACTION"), nullable=True)
    entity_type = Column(String(50), nullable=False, index=True)
    entity_id = Column(Integer, nullable=False, index=True)
    action = Column(String(50), nullable=False)  # create/update/delete/status_change
    before_json = Column(Text, nullable=True)  # JSON stored as text
    after_json = Column(Text, nullable=True)  # JSON stored as text
    created_at = Column(DateTime, nullable=False, default=utcnow, index=True)
    ip_address = Column(String(45), nullable=True)
    
    # Relationships
    store = relationship("Store")
    actor_user = relationship("User", foreign_keys=[actor_user_id], back_populates="audit_logs")
    
    # Composite index
    __table_args__ = (
        Index("IX_audit_logs_entity", "entity_type", "entity_id"),
    )


