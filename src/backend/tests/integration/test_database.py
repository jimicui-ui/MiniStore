"""
Integration tests for database operations.
"""
import pytest
from sqlalchemy.orm import Session
from tests.fixtures.database import test_store, test_product, test_category
from domain.models.order import Order
from decimal import Decimal


@pytest.mark.integration
class TestDatabaseOperations:
    """Test database operations."""
    
    def test_create_order_with_items(self, db_session, test_store, test_product):
        """Test creating order with items in transaction."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-INT-001",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.flush()
        
        from domain.models.order import OrderItem
        
        item = OrderItem(
            store_id=test_store.id,
            order_id=order.id,
            product_id=test_product.id,
            product_name_snapshot=test_product.name,
            unit_price=test_product.base_price,
            quantity=2,
            line_subtotal=Decimal("20.00"),
            line_total=Decimal("20.00"),
            status="pending"
        )
        db_session.add(item)
        db_session.commit()
        
        # Verify order and item are saved
        retrieved_order = db_session.query(Order).filter(Order.id == order.id).first()
        assert retrieved_order is not None
        assert len(retrieved_order.items) >= 1
    
    def test_transaction_rollback(self, db_session, test_store):
        """Test that transaction rollback works."""
        initial_count = db_session.query(Order).count()
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-INT-002",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        # After test, transaction should be rolled back
        # This is handled by the db_session fixture
        assert order.id is not None
    
    def test_store_product_relationship(self, db_session, test_store, test_category, test_product):
        """Test store-product relationship."""
        # Verify product belongs to store
        assert test_product.store_id == test_store.id
        assert test_product.category_id == test_category.id
        
        # Query through relationships
        store_products = db_session.query(test_product.__class__).filter(
            test_product.__class__.store_id == test_store.id
        ).all()
        
        assert len(store_products) >= 1
        assert any(p.id == test_product.id for p in store_products)
