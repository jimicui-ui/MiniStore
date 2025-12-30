"""
Integration tests for order workflow.
"""
import pytest
from decimal import Decimal
from datetime import datetime

from tests.conftest import db_session, test_store, test_user


@pytest.mark.integration
def test_create_order_workflow(db_session, test_store, test_user):
    """Test complete order creation workflow."""
    from domain.services.order_service import OrderService
    from domain.models.product import Product
    from domain.models.category import Category
    
    # Create category
    category = Category(
        store_id=test_store.id,
        name="Test Category",
        is_active=True
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    # Create product
    product = Product(
        store_id=test_store.id,
        category_id=category.id,
        name="Test Product",
        base_price=Decimal("10.00"),
        is_active=True,
        image_url="https://example.com/product.jpg"
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    # Create order
    service = OrderService(db_session)
    items = [
        {
            "product_id": product.id,
            "quantity": 2,
            "options": [],
            "notes": None
        }
    ]
    
    order = service.create_order(
        store_id=test_store.id,
        order_type="walk-in",
        items=items,
        user=test_user
    )
    
    assert order is not None
    assert order.store_id == test_store.id
    assert order.status == "New"
    assert len(order.items) == 1
    assert order.items[0].quantity == 2
    assert order.total_amount > 0


@pytest.mark.integration
def test_order_status_transition(db_session, test_store, test_user):
    """Test order status transitions."""
    from domain.services.order_service import OrderService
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
    service = OrderService(db_session)
    order = service.create_order(
        store_id=test_store.id,
        order_type="walk-in",
        items=[{"product_id": product.id, "quantity": 1, "options": []}],
        user=test_user
    )
    
    assert order.status == "New"
    
    # Update status to Preparing
    order.status = "Preparing"
    db_session.commit()
    db_session.refresh(order)
    
    assert order.status == "Preparing"

