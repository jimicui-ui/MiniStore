"""
API tests for store endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from datetime import time


def test_get_store_requires_auth(client):
    """Test that getting store requires authentication."""
    response = client.get("/api/v1/stores/1")
    assert response.status_code == 401


def test_update_store_requires_admin(client):
    """Test that updating store requires admin role."""
    response = client.put("/api/v1/stores/1", json={"name": "New Name"})
    assert response.status_code == 401


def test_get_store_hours_requires_auth(client):
    """Test that getting store hours requires authentication."""
    response = client.get("/api/v1/stores/1/hours")
    assert response.status_code == 401


def test_check_store_open_public(client, test_store):
    """Test that checking store open status is public."""
    # This endpoint should be public (no auth required)
    # Use the test_store fixture to ensure store exists
    response = client.get(f"/api/v1/stores/{test_store.id}/is-open")
    # Should return 200 since store exists
    assert response.status_code == 200
    data = response.json()
    assert "is_open" in data


def test_get_store_success(client, test_store, auth_token):
    """Test successful store retrieval."""
    response = client.get(
        f"/api/v1/stores/{test_store.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_store.id
    assert data["name"] == "Test Store"


def test_update_store_success(client, test_store, admin_token):
    """Test successful store update."""
    response = client.put(
        f"/api/v1/stores/{test_store.id}",
        json={
            "name": "Updated Store Name",
            "timezone": "America/Los_Angeles",
            "tax_rate": 0.15
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Store Name"
    assert float(data["tax_rate"]) == 0.15


def test_get_store_hours_success(client, test_store, auth_token):
    """Test successful store hours retrieval."""
    response = client.get(
        f"/api/v1/stores/{test_store.id}/hours",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 7  # 7 days of the week


def test_update_store_hours_success(client, test_store, admin_token):
    """Test successful store hours update."""
    hours_data = [
        {
            "day_of_week": day,
            "open_time": "09:00:00",
            "close_time": "17:00:00",
            "is_closed": False
        }
        for day in range(7)
    ]
    
    response = client.put(
        f"/api/v1/stores/{test_store.id}/hours",
        json={"hours": hours_data},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 7


def test_get_store_settings_success(client, test_store, auth_token):
    """Test successful store settings retrieval."""
    response = client.get(
        f"/api/v1/stores/{test_store.id}/settings",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_store.id


def test_update_store_theme_success(client, test_store, admin_token):
    """Test successful store theme update."""
    response = client.put(
        f"/api/v1/stores/{test_store.id}/branding/theme",
        json={
            "theme_primary_color": "#FF0000",
            "theme_secondary_color": "#00FF00",
            "theme_text_color": "#000000"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["theme_primary_color"] == "#FF0000"

