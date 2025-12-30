"""
API tests for payment endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from api.main import app
from domain.models.payment import Payment

client = TestClient(app)


def test_create_payment_requires_auth():
    """Test that creating payment requires authentication."""
    response = client.post("/api/v1/payments", json={
        "order_id": 1,
        "method": "cash",
        "amount": 10.0
    })
    assert response.status_code == 401


def test_get_payment_requires_auth():
    """Test that getting payment requires authentication."""
    response = client.get("/api/v1/payments/1")
    assert response.status_code == 401


def test_get_order_payments_requires_auth():
    """Test that getting order payments requires authentication."""
    # The route is actually at /api/v1/payments/orders/{order_id}/payments
    response = client.get("/api/v1/payments/orders/1/payments")
    assert response.status_code == 401


def test_create_payment_success(client, test_store, test_user, admin_token, db_session):
    """Test successful payment creation."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    response = client.post(
        "/api/v1/payments",
        json={
            "order_id": order.id,
            "method": "cash",
            "amount": 50.00,
            "currency": "USD"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["order_id"] == order.id
    assert data["method"] == "cash"
    # Amount may be returned as string or number
    assert float(data["amount"]) == 50.00


def test_get_payment_success(client, test_store, test_user, auth_token, db_session):
    """Test successful payment retrieval."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        method="cash",
        amount=50.00,
        currency="USD",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    db_session.refresh(payment)
    
    response = client.get(
        f"/api/v1/payments/{payment.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == payment.id


def test_list_payments_success(client, test_store, test_user, auth_token, db_session):
    """Test successful payment listing."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        method="cash",
        amount=50.00,
        currency="USD",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    
    response = client.get(
        f"/api/v1/payments?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_order_payments_success(client, test_store, test_user, auth_token, db_session):
    """Test getting payments for an order."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        method="cash",
        amount=50.00,
        currency="USD",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    
    response = client.get(
        f"/api/v1/payments/orders/{order.id}/payments",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


def test_refund_payment_success(client, test_store, test_user, admin_token, db_session):
    """Test successful payment refund."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        method="cash",
        amount=50.00,
        currency="USD",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    db_session.refresh(payment)
    
    response = client.post(
        f"/api/v1/payments/{payment.id}/refund",
        json={
            "amount": 25.00,
            "reason": "Customer request"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    # Partial refund results in "refunded-partial" status
    assert data["status"] in ["refunded", "refunded-partial"]


def test_void_payment_success(client, test_store, test_user, admin_token, db_session):
    """Test successful payment void."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        method="cash",
        amount=50.00,
        currency="USD",
        status="unpaid"  # Must be unpaid to void
    )
    db_session.add(payment)
    db_session.commit()
    db_session.refresh(payment)
    
    response = client.post(
        f"/api/v1/payments/{payment.id}/void",
        json={
            "reason": "Order cancelled"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "voided"


def test_list_payments_with_filters(client, test_store, test_user, auth_token, db_session):
    """Test listing payments with various filters."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        method="cash",
        amount=50.00,
        currency="USD",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    
    # Test with status filter
    response = client.get(
        f"/api/v1/payments?store_id={test_store.id}&status=paid",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    
    # Test with order_id filter
    response = client.get(
        f"/api/v1/payments?order_id={order.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_create_order_payment_success(client, test_store, test_user, admin_token, db_session):
    """Test creating payment via order endpoint."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    response = client.post(
        f"/api/v1/payments/orders/{order.id}/payments",
        json={
            "order_id": order.id,
            "method": "cash",
            "amount": 50.00,
            "currency": "USD"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["order_id"] == order.id
    assert float(data["amount"]) == 50.00


def test_update_payment_reference(client, test_store, test_user, admin_token, db_session):
    """Test updating payment reference."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        method="cash",
        amount=50.00,
        currency="USD",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    db_session.refresh(payment)
    
    response = client.put(
        f"/api/v1/payments/{payment.id}",
        json={"reference": "REF-12345"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["reference"] == "REF-12345"


def test_update_payment_status_error(client, test_store, test_user, admin_token, db_session):
    """Test that updating payment status directly raises error."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        method="cash",
        amount=50.00,
        currency="USD",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    db_session.refresh(payment)
    
    response = client.put(
        f"/api/v1/payments/{payment.id}",
        json={"status": "refunded"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    # Should return 400 or 422 error
    assert response.status_code in [400, 422]

