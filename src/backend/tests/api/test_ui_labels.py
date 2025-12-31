"""
API tests for UI label endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from domain.models.ui_label import UILabelTranslation


def test_list_ui_labels_requires_auth(client, test_store):
    """Test that listing UI labels requires authentication."""
    response = client.get(f"/api/v1/stores/{test_store.id}/ui-labels")
    assert response.status_code == 401


def test_list_ui_labels_success(client, test_store, test_user, auth_token, db_session):
    """Test listing UI labels."""
    label = UILabelTranslation(
        store_id=test_store.id,
        label_key="welcome",
        language_code="en",
        label_value="Welcome"
    )
    db_session.add(label)
    db_session.commit()
    
    response = client.get(
        f"/api/v1/stores/{test_store.id}/ui-labels",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_list_ui_labels_with_language(client, test_store, test_user, auth_token, db_session):
    """Test listing UI labels with language filter."""
    from domain.models.ui_label import UILabelTranslation
    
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
    
    response = client.get(
        f"/api/v1/stores/{test_store.id}/ui-labels?language=en",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert all(item["language_code"] == "en" for item in data)


def test_get_ui_label_success(client, test_store, test_user, auth_token, db_session):
    """Test getting specific UI label."""
    label = UILabelTranslation(
        store_id=test_store.id,
        label_key="welcome",
        language_code="en",
        label_value="Welcome"
    )
    db_session.add(label)
    db_session.commit()
    
    response = client.get(
        f"/api/v1/stores/{test_store.id}/ui-labels/welcome?language=en",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["label_key"] == "welcome"
    assert data["label_value"] == "Welcome"


def test_get_ui_label_not_found(client, test_store, test_user, auth_token):
    """Test getting non-existent UI label."""
    response = client.get(
        f"/api/v1/stores/{test_store.id}/ui-labels/nonexistent?language=en",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 404


def test_create_ui_label_requires_auth(client, test_store):
    """Test that creating UI label requires authentication."""
    response = client.post(
        f"/api/v1/stores/{test_store.id}/ui-labels",
        json={
            "label_key": "welcome",
            "language_code": "en",
            "label_value": "Welcome"
        }
    )
    assert response.status_code == 401


def test_create_ui_label_success(client, test_store, test_user, admin_token):
    """Test creating UI label."""
    response = client.post(
        f"/api/v1/stores/{test_store.id}/ui-labels",
        json={
            "label_key": "welcome",
            "language_code": "en",
            "label_value": "Welcome"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["label_key"] == "welcome"
    assert data["label_value"] == "Welcome"


def test_update_ui_label_success(client, test_store, test_user, admin_token, db_session):
    """Test updating UI label."""
    label = UILabelTranslation(
        store_id=test_store.id,
        label_key="welcome",
        language_code="en",
        label_value="Welcome"
    )
    db_session.add(label)
    db_session.commit()
    
    response = client.post(
        f"/api/v1/stores/{test_store.id}/ui-labels",
        json={
            "label_key": "welcome",
            "language_code": "en",
            "label_value": "Welcome Back"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["label_value"] == "Welcome Back"


def test_delete_ui_label_success(client, test_store, test_user, admin_token, db_session):
    """Test deleting UI label."""
    label = UILabelTranslation(
        store_id=test_store.id,
        label_key="welcome",
        language_code="en",
        label_value="Welcome"
    )
    db_session.add(label)
    db_session.commit()
    
    response = client.delete(
        f"/api/v1/stores/{test_store.id}/ui-labels/welcome/en",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204

