"""
API tests for product endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from domain.models.product import Product
from domain.models.category import Category


def test_list_products_requires_auth(client):
    """Test that listing products requires authentication."""
    response = client.get("/api/v1/products?store_id=1")
    assert response.status_code == 401


def test_list_products_success(client, test_store, auth_token, db_session):
    """Test successful product listing."""
    from domain.models.product import Product
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    response = client.get(
        f"/api/v1/products?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "pagination" in data
    assert len(data["data"]) > 0


def test_get_product_requires_auth(client):
    """Test that getting product requires authentication."""
    response = client.get("/api/v1/products/1")
    assert response.status_code == 401


def test_get_product_success(client, test_store, auth_token, db_session):
    """Test successful product retrieval."""
    from domain.models.product import Product
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    response = client.get(
        f"/api/v1/products/{product.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == product.id
    assert data["name"] == "Test Product"


def test_create_product_requires_admin(client, test_store):
    """Test that creating products requires admin role."""
    response = client.post("/api/v1/products", json={
        "store_id": test_store.id,
        "name": "Test Product",
        "base_price": 10.0,
        "image_url": "test.jpg"
    })
    assert response.status_code == 401


def test_create_product_success(client, test_store, admin_token):
    """Test successful product creation."""
    response = client.post(
        "/api/v1/products",
        json={
            "store_id": test_store.id,
            "name": "New Product",
            "base_price": 15.50,
            "image_url": "new.jpg",
            "is_active": True
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "New Product"
    assert float(data["base_price"]) == 15.50


def test_update_product_requires_admin(client, test_store, auth_token, db_session):
    """Test that updating product requires admin role."""
    from domain.models.product import Product
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    response = client.put(
        f"/api/v1/products/{product.id}",
        json={"name": "Updated Product", "base_price": 20.00, "image_url": "updated.jpg"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_update_product_success(client, test_store, admin_token, db_session):
    """Test successful product update."""
    from domain.models.product import Product
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    response = client.put(
        f"/api/v1/products/{product.id}",
        json={"name": "Updated Product", "base_price": 20.00, "image_url": "updated.jpg"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Product"
    assert float(data["base_price"]) == 20.00


def test_delete_product_requires_admin(client, test_store, auth_token, db_session):
    """Test that deleting product requires admin role."""
    from domain.models.product import Product
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    response = client.delete(
        f"/api/v1/products/{product.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_delete_product_success(client, test_store, admin_token, db_session):
    """Test successful product deletion."""
    from domain.models.product import Product
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    response = client.delete(
        f"/api/v1/products/{product.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 204


def test_get_product_options_success(client, test_store, auth_token, db_session):
    """Test getting product options."""
    from domain.models.product import Product
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    response = client.get(
        f"/api/v1/products/{product.id}/options",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_update_product_success(client, test_store, admin_token, db_session):
    """Test updating a product."""
    product = Product(
        store_id=test_store.id,
        name="Original Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    response = client.put(
        f"/api/v1/products/{product.id}",
        json={
            "name": "Updated Product",
            "base_price": 15.00,
            "is_active": True
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Product"
    assert float(data["base_price"]) == 15.00


def test_delete_product_success(client, test_store, admin_token, db_session):
    """Test deleting a product."""
    product = Product(
        store_id=test_store.id,
        name="Product to Delete",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    response = client.delete(
        f"/api/v1/products/{product.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204


def test_get_product_not_found(client, auth_token):
    """Test getting non-existent product."""
    response = client.get(
        "/api/v1/products/99999",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 404


def test_delete_product_image_success(client, test_store, admin_token, db_session):
    """Test deleting product image."""
    product = Product(
        store_id=test_store.id,
        name="Product with Image",
        base_price=10.00,
        image_url="/uploads/products/test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    response = client.delete(
        f"/api/v1/products/{product.id}/image",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204

