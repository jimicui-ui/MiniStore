"""
Unit tests for UI label service.
"""
import pytest
from domain.services.ui_label_service import UILabelService
from domain.models.ui_label import UILabelTranslation


def test_get_label_success(db_session, test_store):
    """Test getting UI label."""
    label = UILabelTranslation(
        store_id=test_store.id,
        label_key="welcome",
        language_code="en",
        label_value="Welcome"
    )
    db_session.add(label)
    db_session.commit()
    
    service = UILabelService(db_session)
    result = service.get_label(test_store.id, "welcome", "en")
    
    assert result is not None
    assert result.label_key == "welcome"
    assert result.label_value == "Welcome"


def test_get_label_not_found(db_session, test_store):
    """Test getting non-existent label."""
    service = UILabelService(db_session)
    result = service.get_label(test_store.id, "nonexistent", "en")
    
    assert result is None


def test_list_labels_all(db_session, test_store):
    """Test listing all labels."""
    label1 = UILabelTranslation(
        store_id=test_store.id,
        label_key="welcome",
        language_code="en",
        label_value="Welcome"
    )
    label2 = UILabelTranslation(
        store_id=test_store.id,
        label_key="goodbye",
        language_code="en",
        label_value="Goodbye"
    )
    db_session.add(label1)
    db_session.add(label2)
    db_session.commit()
    
    service = UILabelService(db_session)
    labels = service.list_labels(test_store.id)
    
    assert len(labels) == 2


def test_list_labels_with_language(db_session, test_store):
    """Test listing labels with language filter."""
    label_en = UILabelTranslation(
        store_id=test_store.id,
        label_key="welcome",
        language_code="en",
        label_value="Welcome"
    )
    label_fr = UILabelTranslation(
        store_id=test_store.id,
        label_key="welcome",
        language_code="fr",
        label_value="Bienvenue"
    )
    db_session.add(label_en)
    db_session.add(label_fr)
    db_session.commit()
    
    service = UILabelService(db_session)
    labels = service.list_labels(test_store.id, "en")
    
    assert len(labels) == 1
    assert labels[0].language_code == "en"


def test_create_label(db_session, test_store):
    """Test creating new label."""
    service = UILabelService(db_session)
    label = service.create_or_update_label(
        test_store.id,
        "welcome",
        "en",
        "Welcome"
    )
    
    assert label.label_key == "welcome"
    assert label.label_value == "Welcome"


def test_update_label(db_session, test_store):
    """Test updating existing label."""
    label = UILabelTranslation(
        store_id=test_store.id,
        label_key="welcome",
        language_code="en",
        label_value="Welcome"
    )
    db_session.add(label)
    db_session.commit()
    
    service = UILabelService(db_session)
    updated = service.create_or_update_label(
        test_store.id,
        "welcome",
        "en",
        "Welcome Back"
    )
    
    assert updated.label_value == "Welcome Back"


def test_delete_label_success(db_session, test_store):
    """Test deleting label."""
    label = UILabelTranslation(
        store_id=test_store.id,
        label_key="welcome",
        language_code="en",
        label_value="Welcome"
    )
    db_session.add(label)
    db_session.commit()
    
    service = UILabelService(db_session)
    service.delete_label(test_store.id, "welcome", "en")
    
    result = service.get_label(test_store.id, "welcome", "en")
    assert result is None


def test_delete_label_not_found(db_session, test_store):
    """Test deleting non-existent label (should not raise error)."""
    service = UILabelService(db_session)
    # Should not raise error
    service.delete_label(test_store.id, "nonexistent", "en")

