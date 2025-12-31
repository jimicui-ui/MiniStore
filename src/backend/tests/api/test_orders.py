"""
API tests for order endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from api.main import app
from domain.models.product import Product
from domain.models.order import Order

client = TestClient(app)


def test_create_order_requires_auth():
    """Test that order creation requires authentication."""
    response = client.post("/api/v1/orders", json={
        "store_id": 1,
        "items": []
    })
    
    assert response.status_code == 401  # Unauthorized without token


def test_get_orders_requires_auth():
    """Test that listing orders requires authentication."""
    response = client.get("/api/v1/orders")
    
    assert response.status_code == 401  # Unauthorized without token


def test_get_order_requires_auth():
    """Test that getting order details requires authentication."""
    response = client.get("/api/v1/orders/1")
    
    assert response.status_code == 401  # Unauthorized without token


def test_create_order_success(client, test_store, test_user, auth_token, db_session):
    """Test successful order creation."""
    # Create a product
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
        "/api/v1/orders",
        json={
            "store_id": test_store.id,
            "order_type": "walk-in",  # Use walk-in which doesn't require table or email
            "items": [
                {
                    "product_id": product.id,
                    "quantity": 2,
                    "options": [],
                    "notes": "Test order"
                }
            ]
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["store_id"] == test_store.id
    assert data["order_type"] in ["walk-in", "walk_in"]  # API may normalize
    assert len(data["items"]) == 1


def test_list_orders_success(client, test_store, test_user, auth_token, db_session):
    """Test successful order listing."""
    # Create an order
    from tests.conftest import create_test_order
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
    
    response = client.get(
        f"/api/v1/orders?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "pagination" in data


def test_get_order_success(client, test_store, test_user, auth_token, db_session):
    """Test successful order retrieval."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 20.00)
    
    response = client.get(
        f"/api/v1/orders/{order.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == order.id


def test_update_order_success(client, test_store, test_user, admin_token, db_session):
    """Test successful order update."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 20.00)
    
    # Ensure order is committed and visible
    db_session.commit()
    db_session.refresh(order)
    
    response = client.put(
        f"/api/v1/orders/{order.id}",
        json={
            "customer_name": "John Doe",
            "customer_phone": "1234567890",
            "notes": "Updated notes"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["customer_name"] == "John Doe"


def test_cancel_order_success(client, test_store, test_user, admin_token, db_session):
    """Test successful order cancellation."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 20.00)
    
    # Ensure order is committed and visible
    db_session.commit()
    db_session.refresh(order)
    
    response = client.delete(
        f"/api/v1/orders/{order.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Cancelled"


def test_add_order_items_success(client, test_store, test_user, admin_token, db_session):
    """Test adding items to an order."""
    from tests.conftest import create_test_order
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 0.00)
    
    response = client.post(
        f"/api/v1/orders/{order.id}/items",
        json=[
            {
                "product_id": product.id,
                "quantity": 1,
                "options": [],
                "notes": "New item"
            }
        ],
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) > 0


def test_update_order_status_success(client, test_store, test_user, admin_token, db_session):
    """Test updating order status."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 20.00)
    
    response = client.put(
        f"/api/v1/orders/{order.id}/status",
        json={"status": "Preparing"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Preparing"


def test_get_order_status_history(client, test_store, test_user, auth_token, db_session):
    """Test getting order status history."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 20.00)
    
    response = client.get(
        f"/api/v1/orders/{order.id}/status",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_order_items(client, test_store, test_user, auth_token, db_session):
    """Test getting order items."""
    from domain.models.order import OrderItem
    from tests.conftest import create_test_order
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
    
    from decimal import Decimal
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        unit_price=Decimal("10.00"),
        quantity=2,
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00")
    )
    db_session.add(item)
    db_session.commit()
    
    response = client.get(
        f"/api/v1/orders/{order.id}/items",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


def test_list_orders_with_filters(client, test_store, test_user, auth_token, db_session):
    """Test listing orders with various filters."""
    from tests.conftest import create_test_order
    
    # Create orders with different statuses
    order1 = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    order2 = create_test_order(db_session, test_store.id, "takeaway", "Paid", 75.00)
    
    # Test with status filter
    response = client.get(
        f"/api/v1/orders?store_id={test_store.id}&status=New",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "data" in data or isinstance(data, list)
    
    # Test with order_type filter
    response = client.get(
        f"/api/v1/orders?store_id={test_store.id}&order_type=dine_in",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "data" in data or isinstance(data, list)
    
    # Test with pagination
    response = client.get(
        f"/api/v1/orders?store_id={test_store.id}&page=1&limit=10",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "data" in data or isinstance(data, list)


def test_update_order_success(client, test_store, test_user, auth_token, db_session):
    """Test updating order information."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    response = client.put(
        f"/api/v1/orders/{order.id}",
        json={
            "customer_name": "Updated Customer",
            "customer_phone": "555-9999",
            "notes": "Updated notes"
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["customer_name"] == "Updated Customer"
    assert data["customer_phone"] == "555-9999"


def test_cancel_order_success(client, test_store, test_user, auth_token, db_session):
    """Test cancelling an order."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    response = client.put(
        f"/api/v1/orders/{order.id}/cancel",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Cancelled"


def test_get_order_not_found(client, auth_token):
    """Test getting non-existent order."""
    response = client.get(
        "/api/v1/orders/99999",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 404

