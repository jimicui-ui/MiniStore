"""
UI label service for managing UI label translations.
"""
from typing import Optional, List
from sqlalchemy.orm import Session

from domain.models.ui_label import UILabelTranslation
from domain.exceptions import NotFoundError


class UILabelService:
    """Service for UI label operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_label(
        self,
        store_id: int,
        label_key: str,
        language_code: str = "en"
    ) -> Optional[UILabelTranslation]:
        """Get UI label for a specific key and language."""
        label = self.db.query(UILabelTranslation).filter(
            UILabelTranslation.store_id == store_id,
            UILabelTranslation.label_key == label_key,
            UILabelTranslation.language_code == language_code
        ).first()
        return label
    
    def list_labels(
        self,
        store_id: int,
        language_code: Optional[str] = None
    ) -> List[UILabelTranslation]:
        """List all UI labels for a store."""
        query = self.db.query(UILabelTranslation).filter(
            UILabelTranslation.store_id == store_id
        )
        
        if language_code:
            query = query.filter(UILabelTranslation.language_code == language_code)
        
        return query.order_by(UILabelTranslation.label_key).all()
    
    def create_or_update_label(
        self,
        store_id: int,
        label_key: str,
        language_code: str,
        label_value: str
    ) -> UILabelTranslation:
        """Create or update UI label translation."""
        label = self.db.query(UILabelTranslation).filter(
            UILabelTranslation.store_id == store_id,
            UILabelTranslation.label_key == label_key,
            UILabelTranslation.language_code == language_code
        ).first()
        
        if label:
            label.label_value = label_value
        else:
            label = UILabelTranslation(
                store_id=store_id,
                label_key=label_key,
                language_code=language_code,
                label_value=label_value
            )
            self.db.add(label)
        
        self.db.commit()
        self.db.refresh(label)
        return label
    
    def delete_label(
        self,
        store_id: int,
        label_key: str,
        language_code: str
    ) -> None:
        """Delete UI label translation."""
        label = self.db.query(UILabelTranslation).filter(
            UILabelTranslation.store_id == store_id,
            UILabelTranslation.label_key == label_key,
            UILabelTranslation.language_code == language_code
        ).first()
        
        if label:
            self.db.delete(label)
            self.db.commit()

