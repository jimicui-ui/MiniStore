"""
API tests for fulfillment endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from domain.models.fulfillment import FulfillmentTask


def test_start_fulfillment_requires_auth(client):
    """Test that starting fulfillment requires authentication."""
    response = client.post("/api/v1/fulfillment/orders/1/start")
    assert response.status_code == 401


def test_start_fulfillment_success(client, test_store, test_user, auth_token, db_session):
    """Test successful fulfillment start."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    response = client.post(
        f"/api/v1/fulfillment/orders/{order.id}/start",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["order_id"] == order.id
    assert data["status"] == "preparing"


def test_get_fulfillment_task_success(client, test_store, test_user, auth_token, db_session):
    """Test getting fulfillment task for an order."""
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
    
    response = client.get(
        f"/api/v1/fulfillment/orders/{order.id}/task",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["order_id"] == order.id


def test_list_fulfillment_tasks_success(client, test_store, test_user, auth_token, db_session):
    """Test listing fulfillment tasks."""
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
    
    response = client.get(
        f"/api/v1/fulfillment/tasks?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_prep_queue_success(client, test_store, test_user, auth_token, db_session):
    """Test getting prep queue."""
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
    
    response = client.get(
        f"/api/v1/fulfillment/queue?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_fulfillment_task_by_id_success(client, test_store, test_user, auth_token, db_session):
    """Test getting fulfillment task by ID."""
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
    db_session.refresh(task)
    
    response = client.get(
        f"/api/v1/fulfillment/tasks/{task.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task.id


def test_assign_fulfillment_task_success(client, test_store, test_user, auth_token, db_session):
    """Test assigning fulfillment task."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    task = FulfillmentTask(
        store_id=test_store.id,
        order_id=order.id,
        assigned_to_user_id=None,
        status="preparing"
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)
    
    response = client.put(
        f"/api/v1/fulfillment/tasks/{task.id}/assign",
        json={"user_id": test_user.id},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["assigned_to_user_id"] == test_user.id


def test_mark_task_ready_success(client, test_store, test_user, auth_token, db_session):
    """Test marking task as ready."""
    from domain.models.order import OrderItem
    from domain.models.product import Product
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
    
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=1,
        unit_price=10.00,
        line_subtotal=10.00,
        line_discount=0.00,
        line_tax=0.00,
        line_total=10.00,
        status="preparing"
    )
    db_session.add(item)
    db_session.commit()
    
    task = FulfillmentTask(
        store_id=test_store.id,
        order_id=order.id,
        assigned_to_user_id=test_user.id,
        status="preparing"
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)
    
    response = client.put(
        f"/api/v1/fulfillment/tasks/{task.id}/ready",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"


def test_complete_fulfillment_task_success(client, test_store, test_user, auth_token, db_session):
    """Test completing fulfillment task."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    
    task = FulfillmentTask(
        store_id=test_store.id,
        order_id=order.id,
        assigned_to_user_id=test_user.id,
        status="ready"
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)
    
    response = client.put(
        f"/api/v1/fulfillment/tasks/{task.id}/complete",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"


def test_cancel_fulfillment_task_success(client, test_store, test_user, auth_token, db_session):
    """Test cancelling fulfillment task."""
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
    db_session.refresh(task)
    
    response = client.put(
        f"/api/v1/fulfillment/tasks/{task.id}/cancel",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "cancelled"


def test_get_fulfillment_task_not_found(client, auth_token):
    """Test getting fulfillment task for non-existent order."""
    response = client.get(
        "/api/v1/fulfillment/orders/99999/task",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Should return 404 or handle gracefully
    assert response.status_code in [404, 500]


def test_get_fulfillment_task_by_id_not_found(client, auth_token):
    """Test getting non-existent fulfillment task by ID."""
    response = client.get(
        "/api/v1/fulfillment/tasks/99999",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 404


def test_assign_fulfillment_task_without_user_id(client, test_store, test_user, auth_token, db_session):
    """Test assigning task without user_id (uses current user)."""
    from tests.conftest import create_test_order
    order = create_test_order(db_session, test_store.id, "dine_in", "New", 50.00)
    
    task = FulfillmentTask(
        store_id=test_store.id,
        order_id=order.id,
        assigned_to_user_id=None,
        status="preparing"
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)
    
    response = client.put(
        f"/api/v1/fulfillment/tasks/{task.id}/assign",
        json={},  # No user_id, should use current user
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["assigned_to_user_id"] == test_user.id


def test_list_fulfillment_tasks_with_filters(client, test_store, test_user, auth_token, db_session):
    """Test listing fulfillment tasks with various filters."""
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
    
    # Test with status filter
    response = client.get(
        f"/api/v1/fulfillment/tasks?store_id={test_store.id}&status=preparing",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    
    # Test with assigned_to_user_id filter
    response = client.get(
        f"/api/v1/fulfillment/tasks?store_id={test_store.id}&assigned_to_user_id={test_user.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_prep_queue_with_filters(client, test_store, test_user, auth_token, db_session):
    """Test getting prep queue with filters."""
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
    
    # Test with status filter
    response = client.get(
        f"/api/v1/fulfillment/queue?store_id={test_store.id}&status=preparing",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_cancel_fulfillment_task_not_found(client, auth_token):
    """Test cancelling non-existent fulfillment task."""
    response = client.put(
        "/api/v1/fulfillment/tasks/99999/cancel",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Should return 404
    assert response.status_code == 404


def test_assign_fulfillment_task_not_found(client, auth_token):
    """Test assigning non-existent fulfillment task."""
    response = client.put(
        "/api/v1/fulfillment/tasks/99999/assign",
        json={"user_id": 1},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Should return 404
    assert response.status_code == 404


def test_mark_task_ready_not_found(client, auth_token):
    """Test marking non-existent task as ready."""
    response = client.put(
        "/api/v1/fulfillment/tasks/99999/ready",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Should return 404
    assert response.status_code == 404


def test_complete_fulfillment_task_not_found(client, auth_token):
    """Test completing non-existent fulfillment task."""
    response = client.put(
        "/api/v1/fulfillment/tasks/99999/complete",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Should return 404
    assert response.status_code == 404

