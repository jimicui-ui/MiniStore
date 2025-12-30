"""
API tests for receipt endpoints.
"""
import pytest
from domain.models.order import Order, OrderItem
from domain.models.product import Product
from domain.models.payment import Payment


def test_get_receipt_requires_auth(client):
    """Test that getting receipt requires authentication."""
    response = client.get("/api/v1/orders/1/receipt")
    assert response.status_code == 401


def test_get_receipt_success(client, test_store, auth_token, db_session):
    """Test successful receipt generation (HTML)."""
    from domain.models.order import OrderItem
    from domain.models.product import Product
    from domain.models.payment import Payment
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    from decimal import Decimal
    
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "Completed", 11.00)
    
    order_item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=1,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("10.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("1.00"),
        line_total=Decimal("11.00")
    )
    db_session.add(order_item)
    db_session.commit()
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        amount=Decimal("11.00"),
        method="cash",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    
    response = client.get(
        f"/api/v1/orders/{order.id}/receipt",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/html; charset=utf-8"
    assert b"receipt" in response.content.lower() or b"order" in response.content.lower()


def test_get_receipt_pdf_requires_auth(client):
    """Test that getting receipt PDF requires authentication."""
    response = client.get("/api/v1/orders/1/receipt.pdf")
    assert response.status_code == 401


def test_get_receipt_pdf_success(client, test_store, auth_token, db_session):
    """Test successful receipt PDF generation."""
    from domain.models.order import OrderItem
    from domain.models.product import Product
    from domain.models.payment import Payment
    from tests.conftest import create_test_order
    from decimal import Decimal
    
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "Completed", 11.00)
    
    order_item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=1,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("10.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("1.00"),
        line_total=Decimal("11.00")
    )
    db_session.add(order_item)
    db_session.commit()
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        amount=Decimal("11.00"),
        method="cash",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    
    response = client.get(
        f"/api/v1/orders/{order.id}/receipt.pdf?language=en&format=standard",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"


def test_get_receipt_with_language(client, test_store, auth_token, db_session):
    """Test receipt generation with language parameter."""
    from domain.models.order import OrderItem
    from domain.models.product import Product
    from domain.models.payment import Payment
    from tests.conftest import create_test_order
    from decimal import Decimal
    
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "Completed", 11.00)
    
    order_item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=1,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("10.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("1.00"),
        line_total=Decimal("11.00")
    )
    db_session.add(order_item)
    db_session.commit()
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        amount=Decimal("11.00"),
        method="cash",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    
    response = client.get(
        f"/api/v1/orders/{order.id}/receipt?language=fr",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200

