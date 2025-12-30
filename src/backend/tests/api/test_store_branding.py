"""
API tests for store branding endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from io import BytesIO


def test_upload_store_icon_requires_auth(client):
    """Test that uploading store icon requires authentication."""
    response = client.post("/api/v1/stores/1/branding/icon", files={"file": ("icon.jpg", BytesIO(b"fake image"), "image/jpeg")})
    assert response.status_code == 401


def test_upload_store_icon_success(client, test_store, admin_token):
    """Test uploading store icon."""
    file_content = b"fake icon image"
    response = client.post(
        f"/api/v1/stores/{test_store.id}/branding/icon",
        files={"file": ("icon.jpg", BytesIO(file_content), "image/jpeg")},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "icon_url" in data


def test_upload_store_logo_success(client, test_store, admin_token):
    """Test uploading store logo."""
    file_content = b"fake logo image"
    response = client.post(
        f"/api/v1/stores/{test_store.id}/branding/logo",
        files={"file": ("logo.jpg", BytesIO(file_content), "image/jpeg")},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "logo_url" in data


def test_upload_store_background_success(client, test_store, admin_token):
    """Test uploading store background."""
    file_content = b"fake background image"
    response = client.post(
        f"/api/v1/stores/{test_store.id}/branding/background",
        files={"file": ("bg.jpg", BytesIO(file_content), "image/jpeg")},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "background_image_url" in data


def test_delete_store_icon_success(client, test_store, admin_token, db_session):
    """Test deleting store icon."""
    test_store.icon_url = "/files/branding/icon/test.jpg"
    db_session.commit()
    
    response = client.delete(
        f"/api/v1/stores/{test_store.id}/branding/icon",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204


def test_delete_store_logo_success(client, test_store, admin_token, db_session):
    """Test deleting store logo."""
    test_store.logo_url = "/files/branding/logo/test.jpg"
    db_session.commit()
    
    response = client.delete(
        f"/api/v1/stores/{test_store.id}/branding/logo",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204


def test_delete_store_background_success(client, test_store, admin_token, db_session):
    """Test deleting store background."""
    test_store.background_image_url = "/files/branding/background/test.jpg"
    db_session.commit()
    
    response = client.delete(
        f"/api/v1/stores/{test_store.id}/branding/background",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204

