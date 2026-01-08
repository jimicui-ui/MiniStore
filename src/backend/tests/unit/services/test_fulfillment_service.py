"""
Unit tests for fulfillment service.
"""
import pytest
from domain.services.fulfillment_service import FulfillmentService
from domain.exceptions import NotFoundError
from tests.fixtures.database import test_store, test_product, test_admin_user
from domain.models.order import Order
from decimal import Decimal


@pytest.mark.unit
class TestFulfillmentService:
    """Test fulfillment service."""
    
    def test_start_fulfillment(self, db_session, test_store, test_product, test_admin_user):
        """Test starting fulfillment task."""
        # Create an order
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-001",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        service = FulfillmentService(db_session)
        
        task = service.start_fulfillment(order.id, test_admin_user.id)
        
        assert task.id is not None
        assert task.order_id == order.id
        assert task.assigned_to_user_id == test_admin_user.id
        assert task.status == "preparing"
        assert task.started_at is not None
        
        # Verify order status updated
        db_session.refresh(order)
        assert order.status == "Preparing"
    
    def test_start_fulfillment_order_not_found(self, db_session, test_admin_user):
        """Test starting fulfillment for non-existent order."""
        service = FulfillmentService(db_session)
        
        with pytest.raises(NotFoundError):
            service.start_fulfillment(99999, test_admin_user.id)
    
    def test_get_fulfillment_task(self, db_session, test_store, test_product, test_admin_user):
        """Test getting fulfillment task."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-002",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        service = FulfillmentService(db_session)
        task = service.start_fulfillment(order.id, test_admin_user.id)
        
        retrieved = service.get_fulfillment_task(order.id)
        
        assert retrieved.id == task.id
        assert retrieved.order_id == order.id
    
    def test_get_fulfillment_task_not_found(self, db_session):
        """Test getting non-existent fulfillment task."""
        service = FulfillmentService(db_session)
        
        with pytest.raises(NotFoundError):
            service.get_fulfillment_task(99999)
    
    def test_list_fulfillment_tasks(self, db_session, test_store, test_product, test_admin_user):
        """Test listing fulfillment tasks."""
        # Create orders and tasks
        for i in range(2):
            order = Order(
                store_id=test_store.id,
                order_number=f"ORD-TEST-{i}",
                source="cashier",
                order_type="walk-in",
                status="New",
                subtotal_amount=Decimal("50.00"),
                total_amount=Decimal("50.00")
            )
            db_session.add(order)
            db_session.commit()
            db_session.refresh(order)
            
            service = FulfillmentService(db_session)
            service.start_fulfillment(order.id, test_admin_user.id)
        
        service = FulfillmentService(db_session)
        tasks = service.list_fulfillment_tasks(store_id=test_store.id)
        
        assert len(tasks) >= 2
    
    def test_list_fulfillment_tasks_with_status_filter(self, db_session, test_store, test_product, test_admin_user):
        """Test listing fulfillment tasks with status filter."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-003",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        service = FulfillmentService(db_session)
        service.start_fulfillment(order.id, test_admin_user.id)
        
        tasks = service.list_fulfillment_tasks(store_id=test_store.id, status="preparing")
        
        assert all(t.status == "preparing" for t in tasks)
    
    def test_list_fulfillment_tasks_with_user_filter(self, db_session, test_store, test_product, test_admin_user):
        """Test listing fulfillment tasks with user filter."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-004",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        service = FulfillmentService(db_session)
        service.start_fulfillment(order.id, test_admin_user.id)
        
        tasks = service.list_fulfillment_tasks(assigned_to_user_id=test_admin_user.id)
        
        assert all(t.assigned_to_user_id == test_admin_user.id for t in tasks)
