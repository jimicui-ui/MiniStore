"""
Integration tests for payment workflow.
"""
import pytest
from decimal import Decimal

from tests.conftest import db_session, test_store, test_user


@pytest.mark.integration
def test_payment_workflow(db_session, test_store, test_user):
    """Test complete payment workflow."""
    from domain.services.order_service import OrderService
    from domain.services.payment_service import PaymentService
    from domain.models.product import Product
    
    # Create product
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=Decimal("10.00"),
        is_active=True,
        image_url="https://example.com/product.jpg"
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    # Create order
    order_service = OrderService(db_session)
    order = order_service.create_order(
        store_id=test_store.id,
        order_type="walk-in",
        items=[{"product_id": product.id, "quantity": 1, "options": []}],
        user=test_user
    )
    
    # Mark order as "Pending for Bill"
    order.status = "Pending for Bill"
    db_session.commit()
    db_session.refresh(order)
    
    # Create payment
    payment_service = PaymentService(db_session)
    payment = payment_service.create_payment(
        order_id=order.id,
        method="cash",
        amount=order.total_amount,
        currency="USD"
    )
    
    assert payment is not None
    assert payment.amount == order.total_amount
    assert payment.status == "paid"
    
    # Order status should be updated to "Paid"
    db_session.refresh(order)
    assert order.status == "Paid"

