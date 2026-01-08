"""
Integration tests for multi-step workflows.
"""
import pytest
from decimal import Decimal
from tests.fixtures.database import test_store, test_product, test_admin_user
from domain.models.order import Order
from domain.models.payment import Payment
from domain.services.order_service import OrderService
from domain.services.payment_service import PaymentService
from domain.services.fulfillment_service import FulfillmentService


@pytest.mark.integration
class TestOrderWorkflows:
    """Test complete order workflows."""
    
    def test_order_creation_to_payment_workflow(self, db_session, test_store, test_product, test_admin_user):
        """Test complete workflow: order creation → payment."""
        # Create order
        order_service = OrderService(db_session)
        order = order_service.create_order(
            store_id=test_store.id,
            order_type="walk-in",
            items=[
                {
                    "product_id": test_product.id,
                    "quantity": 2,
                    "unit_price": float(test_product.base_price)
                }
            ],
            user=test_admin_user,
            ignore_store_hours=True
        )
        
        assert order.status == "New"
        
        # Process payment
        payment_service = PaymentService(db_session)
        payment = payment_service.create_payment(
            order_id=order.id,
            method="cash",
            amount=order.total_amount
        )
        
        assert payment.status == "paid"
        
        # Verify order status updated
        db_session.refresh(order)
        assert order.status == "Paid"
    
    def test_order_fulfillment_workflow(self, db_session, test_store, test_product, test_admin_user):
        """Test complete workflow: order → fulfillment → ready."""
        # Create order
        order_service = OrderService(db_session)
        order = order_service.create_order(
            store_id=test_store.id,
            order_type="walk-in",
            items=[
                {
                    "product_id": test_product.id,
                    "quantity": 1,
                    "unit_price": float(test_product.base_price)
                }
            ],
            user=test_admin_user,
            ignore_store_hours=True
        )
        
        # Start fulfillment
        fulfillment_service = FulfillmentService(db_session)
        task = fulfillment_service.start_fulfillment(order.id, test_admin_user.id)
        
        assert task.status == "preparing"
        
        # Verify order status updated
        db_session.refresh(order)
        assert order.status == "Preparing"
