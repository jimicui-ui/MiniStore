"""
UI Label Translation model.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from db.base import Base, utcnow


class UILabelTranslation(Base):
    """UI label translation model for frontend UI labels/buttons."""
    __tablename__ = "ui_label_translations"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    label_key = Column(String(255), nullable=False)  # e.g., 'button.add_to_cart', 'label.total'
    language_code = Column(String(10), nullable=False)  # en, fr, zh
    label_value = Column(String(500), nullable=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    
    # Relationships
    store = relationship("Store", back_populates="ui_labels")
    
    # Unique constraint
    __table_args__ = (
        Index("IX_ui_label_translations_unique", "store_id", "label_key", "language_code", unique=True),
        Index("IX_ui_label_translations_store_language", "store_id", "language_code"),
    )


