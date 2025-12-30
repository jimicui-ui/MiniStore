"""
Unit tests for fulfillment service.
"""
import pytest
from domain.services.fulfillment_service import FulfillmentService
from domain.models.fulfillment import FulfillmentTask
from domain.exceptions import NotFoundError


def test_start_fulfillment(db_session, test_store, test_user):
    """Test starting fulfillment."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    service = FulfillmentService(db_session)
    task = service.start_fulfillment(order.id, test_user.id)
    
    assert task.order_id == order.id
    assert task.assigned_to_user_id == test_user.id
    assert task.status == "preparing"
    assert order.status == "Preparing"


def test_start_fulfillment_order_not_found(db_session):
    """Test starting fulfillment with non-existent order."""
    service = FulfillmentService(db_session)
    
    with pytest.raises(NotFoundError):
        service.start_fulfillment(999, 1)


def test_get_fulfillment_task(db_session, test_store, test_user):
    """Test getting fulfillment task."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    task = FulfillmentTask(
        store_id=test_store.id,
        order_id=order.id,
        assigned_to_user_id=test_user.id,
        status="preparing"
    )
    db_session.add(task)
    db_session.commit()
    
    service = FulfillmentService(db_session)
    retrieved_task = service.get_fulfillment_task(order.id)
    
    assert retrieved_task.id == task.id
    assert retrieved_task.order_id == order.id


def test_get_fulfillment_task_not_found(db_session):
    """Test getting fulfillment task that doesn't exist."""
    service = FulfillmentService(db_session)
    
    with pytest.raises(NotFoundError):
        service.get_fulfillment_task(999)


def test_list_fulfillment_tasks(db_session, test_store, test_user):
    """Test listing fulfillment tasks."""
    from tests.conftest import create_test_order
    order1 = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    order2 = create_test_order(db_session, test_store.id, "takeout", "New", 30.00)
    
    task1 = FulfillmentTask(
        store_id=test_store.id,
        order_id=order1.id,
        assigned_to_user_id=test_user.id,
        status="preparing"
    )
    task2 = FulfillmentTask(
        store_id=test_store.id,
        order_id=order2.id,
        assigned_to_user_id=test_user.id,
        status="ready"
    )
    db_session.add_all([task1, task2])
    db_session.commit()
    
    service = FulfillmentService(db_session)
    tasks = service.list_fulfillment_tasks(store_id=test_store.id)
    
    assert len(tasks) == 2


def test_list_fulfillment_tasks_with_filters(db_session, test_store, test_user):
    """Test listing fulfillment tasks with filters."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    task = FulfillmentTask(
        store_id=test_store.id,
        order_id=order.id,
        assigned_to_user_id=test_user.id,
        status="preparing"
    )
    db_session.add(task)
    db_session.commit()
    
    service = FulfillmentService(db_session)
    tasks = service.list_fulfillment_tasks(
        store_id=test_store.id,
        status="preparing",
        assigned_to_user_id=test_user.id
    )
    
    assert len(tasks) == 1
    assert tasks[0].status == "preparing"

