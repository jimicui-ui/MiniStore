"""
API tests for category endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from domain.models.category import Category


def test_list_categories_requires_auth(client):
    """Test that listing categories requires authentication."""
    response = client.get("/api/v1/categories?store_id=1")
    assert response.status_code == 401


def test_list_categories_success(client, test_store, auth_token, db_session):
    """Test successful category listing."""
    from domain.models.category import Category
    
    # Create test category
    category = Category(
        store_id=test_store.id,
        name="Test Category",
        sort_order=1,
        is_active=True
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    response = client.get(
        f"/api/v1/categories?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


def test_get_category_requires_auth(client, test_store):
    """Test that getting category requires authentication."""
    response = client.get("/api/v1/categories/1")
    assert response.status_code == 401


def test_get_category_success(client, test_store, auth_token, db_session):
    """Test successful category retrieval."""
    from domain.models.category import Category
    
    category = Category(
        store_id=test_store.id,
        name="Test Category",
        sort_order=1,
        is_active=True
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    response = client.get(
        f"/api/v1/categories/{category.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == category.id
    assert data["name"] == "Test Category"


def test_create_category_requires_admin(client, test_store):
    """Test that creating category requires admin role."""
    response = client.post("/api/v1/categories", json={
        "store_id": test_store.id,
        "name": "New Category",
        "sort_order": 1,
        "is_active": True
    })
    assert response.status_code == 401


def test_create_category_success(client, test_store, admin_token):
    """Test successful category creation."""
    response = client.post(
        "/api/v1/categories",
        json={
            "store_id": test_store.id,
            "name": "New Category",
            "sort_order": 1,
            "is_active": True
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "New Category"
    assert data["store_id"] == test_store.id


def test_update_category_requires_admin(client, test_store, auth_token, db_session):
    """Test that updating category requires admin role."""
    from domain.models.category import Category
    
    category = Category(
        store_id=test_store.id,
        name="Test Category",
        sort_order=1,
        is_active=True
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    response = client.put(
        f"/api/v1/categories/{category.id}",
        json={"name": "Updated Category", "sort_order": 2, "is_active": True},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_update_category_success(client, test_store, admin_token, db_session):
    """Test successful category update."""
    from domain.models.category import Category
    
    category = Category(
        store_id=test_store.id,
        name="Test Category",
        sort_order=1,
        is_active=True
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    response = client.put(
        f"/api/v1/categories/{category.id}",
        json={"name": "Updated Category", "sort_order": 2, "is_active": True},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Category"
    assert data["sort_order"] == 2


def test_delete_category_requires_admin(client, test_store, auth_token, db_session):
    """Test that deleting category requires admin role."""
    from domain.models.category import Category
    
    category = Category(
        store_id=test_store.id,
        name="Test Category",
        sort_order=1,
        is_active=True
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    response = client.delete(
        f"/api/v1/categories/{category.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_delete_category_success(client, test_store, admin_token, db_session):
    """Test successful category deletion."""
    from domain.models.category import Category
    
    category = Category(
        store_id=test_store.id,
        name="Test Category",
        sort_order=1,
        is_active=True
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    response = client.delete(
        f"/api/v1/categories/{category.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 204

