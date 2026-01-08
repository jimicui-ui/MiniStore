"""
Unit tests for UI label service.
"""
import pytest
from domain.services.ui_label_service import UILabelService
from tests.fixtures.database import test_store
from domain.models.ui_label import UILabelTranslation


@pytest.mark.unit
class TestUILabelService:
    """Test UI label service."""
    
    def test_get_label_success(self, db_session, test_store):
        """Test getting UI label."""
        label = UILabelTranslation(
            store_id=test_store.id,
            label_key="button.add_to_cart",
            language_code="en",
            label_value="Add to Cart"
        )
        db_session.add(label)
        db_session.commit()
        
        service = UILabelService(db_session)
        
        retrieved = service.get_label(test_store.id, "button.add_to_cart", "en")
        
        assert retrieved is not None
        assert retrieved.label_value == "Add to Cart"
    
    def test_get_label_not_found(self, db_session, test_store):
        """Test getting non-existent label."""
        service = UILabelService(db_session)
        
        label = service.get_label(test_store.id, "nonexistent.key", "en")
        
        assert label is None
    
    def test_list_labels(self, db_session, test_store):
        """Test listing UI labels."""
        label1 = UILabelTranslation(
            store_id=test_store.id,
            label_key="button.add_to_cart",
            language_code="en",
            label_value="Add to Cart"
        )
        label2 = UILabelTranslation(
            store_id=test_store.id,
            label_key="button.checkout",
            language_code="en",
            label_value="Checkout"
        )
        db_session.add_all([label1, label2])
        db_session.commit()
        
        service = UILabelService(db_session)
        
        labels = service.list_labels(test_store.id)
        
        assert len(labels) >= 2
    
    def test_list_labels_with_language(self, db_session, test_store):
        """Test listing labels with language filter."""
        label_en = UILabelTranslation(
            store_id=test_store.id,
            label_key="button.test",
            language_code="en",
            label_value="Test"
        )
        label_fr = UILabelTranslation(
            store_id=test_store.id,
            label_key="button.test",
            language_code="fr",
            label_value="Test FR"
        )
        db_session.add_all([label_en, label_fr])
        db_session.commit()
        
        service = UILabelService(db_session)
        
        labels = service.list_labels(test_store.id, language_code="fr")
        
        assert all(l.language_code == "fr" for l in labels)
    
    def test_create_label(self, db_session, test_store):
        """Test creating UI label."""
        service = UILabelService(db_session)
        
        label = service.create_or_update_label(
            store_id=test_store.id,
            label_key="button.new",
            language_code="en",
            label_value="New Button"
        )
        
        assert label.id is not None
        assert label.label_key == "button.new"
        assert label.label_value == "New Button"
    
    def test_update_label(self, db_session, test_store):
        """Test updating existing label."""
        service = UILabelService(db_session)
        
        # Create label
        label = service.create_or_update_label(
            store_id=test_store.id,
            label_key="button.update",
            language_code="en",
            label_value="Original"
        )
        
        # Update label
        updated = service.create_or_update_label(
            store_id=test_store.id,
            label_key="button.update",
            language_code="en",
            label_value="Updated"
        )
        
        assert updated.id == label.id
        assert updated.label_value == "Updated"
    
    def test_delete_label(self, db_session, test_store):
        """Test deleting label."""
        service = UILabelService(db_session)
        
        label = service.create_or_update_label(
            store_id=test_store.id,
            label_key="button.delete",
            language_code="en",
            label_value="Delete"
        )
        
        service.delete_label(test_store.id, "button.delete", "en")
        
        retrieved = service.get_label(test_store.id, "button.delete", "en")
        assert retrieved is None
