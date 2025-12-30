"""
API tests for order item endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from domain.models.order import OrderItem
from decimal import Decimal


def test_get_order_item_requires_auth(client):
    """Test that getting order item requires authentication."""
    response = client.get("/api/v1/order-items/1")
    assert response.status_code == 401


def test_get_order_item_success(client, test_store, test_user, auth_token, db_session):
    """Test getting order item."""
    from tests.conftest import create_test_order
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 20.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00")
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    
    response = client.get(
        f"/api/v1/order-items/{item.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == item.id
    assert data["quantity"] == 2


def test_get_order_item_not_found(client, auth_token):
    """Test getting non-existent order item."""
    response = client.get(
        "/api/v1/order-items/99999",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 404


def test_update_order_item_requires_auth(client):
    """Test that updating order item requires authentication."""
    response = client.put("/api/v1/order-items/1", json={"quantity": 3})
    assert response.status_code == 401


def test_update_order_item_success(client, test_store, test_user, admin_token, db_session):
    """Test updating order item."""
    from tests.conftest import create_test_order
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 20.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00")
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    
    response = client.put(
        f"/api/v1/order-items/{item.id}",
        json={"quantity": 3, "notes": "Updated notes"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["quantity"] == 3
    assert data["notes"] == "Updated notes"


def test_update_order_item_invalid_quantity(client, test_store, test_user, admin_token, db_session):
    """Test updating order item with invalid quantity."""
    from tests.conftest import create_test_order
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 20.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00")
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    
    response = client.put(
        f"/api/v1/order-items/{item.id}",
        json={"quantity": 0},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 400


def test_update_order_item_paid_order(client, test_store, test_user, admin_token, db_session):
    """Test updating order item in paid order fails."""
    from tests.conftest import create_test_order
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "Paid", 20.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00")
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    
    response = client.put(
        f"/api/v1/order-items/{item.id}",
        json={"quantity": 3},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code in [400, 422]


def test_delete_order_item_success(client, test_store, test_user, admin_token, db_session):
    """Test deleting order item."""
    from tests.conftest import create_test_order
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 20.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00")
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    
    response = client.delete(
        f"/api/v1/order-items/{item.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204


def test_update_order_item_status_success(client, test_store, test_user, auth_token, db_session):
    """Test updating order item status."""
    from tests.conftest import create_test_order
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 20.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00"),
        status="preparing"
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    
    response = client.put(
        f"/api/v1/order-items/{item.id}/status",
        json={"status": "ready_for_pickup"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready_for_pickup"

