"""
Integration tests for fulfillment workflow.
"""
import pytest
from decimal import Decimal

from tests.conftest import db_session, test_store, test_user


@pytest.mark.integration
def test_fulfillment_workflow(db_session, test_store, test_user):
    """Test complete fulfillment workflow."""
    from domain.services.order_service import OrderService
    from domain.services.fulfillment_service import FulfillmentService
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
    
    assert order.status == "New"
    
    # Start fulfillment
    fulfillment_service = FulfillmentService(db_session)
    task = fulfillment_service.start_fulfillment(order.id, test_user.id)
    
    assert task is not None
    assert task.status == "preparing"
    assert task.assigned_to_user_id == test_user.id
    
    # Order status should be updated to "Preparing"
    db_session.refresh(order)
    assert order.status == "Preparing"

