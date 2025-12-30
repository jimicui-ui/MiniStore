"""
API tests for product option endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from domain.models.product import ProductOption, ProductOptionValue


def test_create_product_option_requires_auth(client):
    """Test that creating product option requires authentication."""
    response = client.post(
        "/api/v1/product-options/",
        json={
            "store_id": 1,
            "product_id": 1,
            "name": "Size",
            "selection_type": "single",
            "is_required": False
        }
    )
    assert response.status_code == 401


def test_create_product_option_success(client, test_store, admin_token, db_session):
    """Test creating product option."""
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
    
    response = client.post(
        "/api/v1/product-options/",
        json={
            "store_id": test_store.id,
            "product_id": product.id,
            "name": "Size",
            "selection_type": "single",
            "is_required": False,
            "min_select": 0,
            "max_select": 1,
            "sort_order": 0
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Size"
    assert data["selection_type"] == "single"


def test_update_product_option_success(client, test_store, admin_token, db_session):
    """Test updating product option."""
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
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    response = client.put(
        f"/api/v1/product-options/{option.id}",
        json={
            "name": "Updated Size",
            "is_required": True
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Size"
    assert data["is_required"] is True


def test_delete_product_option_success(client, test_store, admin_token, db_session):
    """Test deleting product option."""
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
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    response = client.delete(
        f"/api/v1/product-options/{option.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204


def test_create_option_value_success(client, test_store, admin_token, db_session):
    """Test creating option value."""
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
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    response = client.post(
        f"/api/v1/product-options/{option.id}/values",
        json={
            "store_id": test_store.id,
            "name": "Large",
            "price_delta": 2.00,
            "is_active": True,
            "sort_order": 0
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Large"
    assert float(data["price_delta"]) == 2.00


def test_update_option_value_success(client, test_store, admin_token, db_session):
    """Test updating option value."""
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
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    value = ProductOptionValue(
        store_id=test_store.id,
        option_id=option.id,
        name="Large",
        price_delta=2.00,
        is_active=True
    )
    db_session.add(value)
    db_session.commit()
    db_session.refresh(value)
    
    response = client.put(
        f"/api/v1/product-options/values/{value.id}",
        json={
            "name": "Extra Large",
            "price_delta": 3.00,
            "is_active": True
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Extra Large"
    assert float(data["price_delta"]) == 3.00


def test_delete_option_value_success(client, test_store, admin_token, db_session):
    """Test deleting option value."""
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
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    value = ProductOptionValue(
        store_id=test_store.id,
        option_id=option.id,
        name="Large",
        price_delta=2.00,
        is_active=True
    )
    db_session.add(value)
    db_session.commit()
    db_session.refresh(value)
    
    response = client.delete(
        f"/api/v1/product-options/values/{value.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204

