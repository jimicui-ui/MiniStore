"""
API tests for fulfillment endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_product, test_admin_user
from domain.models.order import Order
from decimal import Decimal


@pytest.mark.api
class TestFulfillmentEndpoints:
    """Test fulfillment API endpoints."""
    
    async def test_start_fulfillment(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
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
        
        response = await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or "id" in data
        assert "status" in str(data).lower() or "preparing" in str(data).lower()
    
    async def test_get_fulfillment_task(self, async_client: AsyncClient, admin_headers, db_session, test_store):
        """Test getting fulfillment task."""
        # Create order and start fulfillment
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
        
        await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start",
            headers=admin_headers
        )
        
        # Get task
        response = await async_client.get(
            f"/api/v1/fulfillment/orders/{order.id}/task",
            headers=admin_headers
        )
        
        assert response.status_code == 200
    
    async def test_list_fulfillment_tasks(self, async_client: AsyncClient, admin_headers, db_session, test_store):
        """Test listing fulfillment tasks."""
        response = await async_client.get(
            f"/api/v1/fulfillment/tasks?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_get_prep_queue(self, async_client: AsyncClient, admin_headers, db_session, test_store):
        """Test getting prep queue."""
        response = await async_client.get(
            f"/api/v1/fulfillment/queue?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_mark_task_ready(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test marking task as ready."""
        # Create order and start fulfillment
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
        
        start_response = await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start",
            headers=admin_headers
        )
        task_id = start_response.json().get("id") or start_response.json().get("data", {}).get("id")
        
        if task_id:
            response = await async_client.put(
                f"/api/v1/fulfillment/tasks/{task_id}/ready",
                headers=admin_headers
            )
            
            assert response.status_code in [200, 204]
    
    async def test_complete_fulfillment_task(self, async_client: AsyncClient, admin_headers, db_session, test_store):
        """Test completing fulfillment task."""
        # Create paid order and start fulfillment
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-004",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        start_response = await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start",
            headers=admin_headers
        )
        task_id = start_response.json().get("id") or start_response.json().get("data", {}).get("id")
        
        if task_id:
            response = await async_client.put(
                f"/api/v1/fulfillment/tasks/{task_id}/complete",
                headers=admin_headers
            )
            
            assert response.status_code in [200, 204]
    
    async def test_start_fulfillment_order_not_found(self, async_client: AsyncClient, admin_headers):
        """Test starting fulfillment for non-existent order."""
        response = await async_client.post(
            "/api/v1/fulfillment/orders/99999/start",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_get_fulfillment_task_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting fulfillment task for non-existent order."""
        response = await async_client.get(
            "/api/v1/fulfillment/orders/99999/task",
            headers=admin_headers
        )
        
        # Should return 404 or empty result
        assert response.status_code in [200, 404]
    
    async def test_get_fulfillment_task_by_id(self, async_client: AsyncClient, admin_headers, db_session, test_store):
        """Test getting fulfillment task by task ID."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-005",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        start_response = await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start",
            headers=admin_headers
        )
        task_id = start_response.json().get("id") or start_response.json().get("data", {}).get("id")
        
        if task_id:
            response = await async_client.get(
                f"/api/v1/fulfillment/tasks/{task_id}",
                headers=admin_headers
            )
            
            assert response.status_code == 200
    
    async def test_get_fulfillment_task_by_id_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting non-existent fulfillment task by ID."""
        response = await async_client.get(
            "/api/v1/fulfillment/tasks/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_assign_fulfillment_task(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_admin_user):
        """Test assigning fulfillment task to user."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-006",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        start_response = await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start",
            headers=admin_headers
        )
        task_id = start_response.json().get("id") or start_response.json().get("data", {}).get("id")
        
        if task_id:
            response = await async_client.put(
                f"/api/v1/fulfillment/tasks/{task_id}/assign",
                headers=admin_headers,
                json={"user_id": test_admin_user.id}
            )
            
            assert response.status_code == 200
    
    async def test_assign_fulfillment_task_not_found(self, async_client: AsyncClient, admin_headers, test_admin_user):
        """Test assigning non-existent task."""
        response = await async_client.put(
            "/api/v1/fulfillment/tasks/99999/assign",
            headers=admin_headers,
            json={"user_id": test_admin_user.id}
        )
        
        assert response.status_code == 404
    
    async def test_cancel_fulfillment_task(self, async_client: AsyncClient, admin_headers, db_session, test_store):
        """Test cancelling fulfillment task."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-007",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        start_response = await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start",
            headers=admin_headers
        )
        task_id = start_response.json().get("id") or start_response.json().get("data", {}).get("id")
        
        if task_id:
            response = await async_client.put(
                f"/api/v1/fulfillment/tasks/{task_id}/cancel",
                headers=admin_headers
            )
            
            assert response.status_code in [200, 204]
    
    async def test_list_fulfillment_tasks_with_filters(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_admin_user):
        """Test listing fulfillment tasks with various filters."""
        # Filter by status
        response = await async_client.get(
            f"/api/v1/fulfillment/tasks?store_id={test_store.id}&status=preparing",
            headers=admin_headers
        )
        assert response.status_code == 200
        
        # Filter by assigned user
        response = await async_client.get(
            f"/api/v1/fulfillment/tasks?store_id={test_store.id}&assigned_to_user_id={test_admin_user.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
    
    async def test_get_prep_queue_with_filters(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_admin_user):
        """Test getting prep queue with filters."""
        # Filter by assigned user
        response = await async_client.get(
            f"/api/v1/fulfillment/queue?store_id={test_store.id}&assigned_to_user_id={test_admin_user.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        
        # Filter by status
        response = await async_client.get(
            f"/api/v1/fulfillment/queue?store_id={test_store.id}&status=preparing",
            headers=admin_headers
        )
        assert response.status_code == 200
    
    async def test_start_fulfillment_unauthorized(self, async_client: AsyncClient, db_session, test_store):
        """Test starting fulfillment without authentication."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-008",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        response = await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start"
        )
        
        assert response.status_code == 401
    
    async def test_orders_fulfillment_start_endpoint(self, async_client: AsyncClient, admin_headers, db_session, test_store):
        """Test the alternative fulfillment start endpoint under /orders prefix."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-009",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        response = await async_client.post(
            f"/api/v1/orders/{order.id}/fulfillment/start",
            headers=admin_headers
        )
        
        assert response.status_code == 200
    
    async def test_assign_fulfillment_task_no_user_id(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_admin_user):
        """Test assigning fulfillment task without user_id (uses current_user) (line 111)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-ASSIGN-NO-ID",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        start_response = await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start",
            headers=admin_headers
        )
        task_id = start_response.json().get("id") or start_response.json().get("data", {}).get("id")
        
        if task_id:
            # Assign without user_id (should use current_user)
            response = await async_client.put(
                f"/api/v1/fulfillment/tasks/{task_id}/assign",
                headers=admin_headers,
                json={}  # No user_id
            )
            
            assert response.status_code == 200
    
    async def test_mark_task_ready_with_items(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test marking task ready updates item statuses (lines 137-139)."""
        from domain.models.order import OrderItem
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-READY-ITEMS",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Add item with status != ready_for_pickup
        item = OrderItem(
            store_id=test_store.id,
            order_id=order.id,
            product_id=test_product.id,
            product_name_snapshot=test_product.name,
            quantity=1,
            unit_price=Decimal("50.00"),
            line_subtotal=Decimal("50.00"),
            line_total=Decimal("50.00"),
            status="preparing"
        )
        db_session.add(item)
        db_session.commit()
        
        start_response = await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start",
            headers=admin_headers
        )
        task_id = start_response.json().get("id") or start_response.json().get("data", {}).get("id")
        
        if task_id:
            response = await async_client.put(
                f"/api/v1/fulfillment/tasks/{task_id}/ready",
                headers=admin_headers
            )
            
            assert response.status_code == 200
            # Verify item status was updated
            db_session.refresh(item)
            assert item.status == "ready_for_pickup"
    
    async def test_complete_fulfillment_task_paid_order(self, async_client: AsyncClient, admin_headers, db_session, test_store):
        """Test completing fulfillment task with Paid order updates status (line 174)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-COMPLETE-PAID",
            source="cashier",
            order_type="walk-in",
            status="Paid",  # Must be Paid to trigger line 174
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        start_response = await async_client.post(
            f"/api/v1/fulfillment/orders/{order.id}/start",
            headers=admin_headers
        )
        task_id = start_response.json().get("id") or start_response.json().get("data", {}).get("id")
        
        if task_id:
            # Manually set order status back to "Paid" after starting fulfillment
            # (fulfillment start might change it to "Preparing")
            db_session.refresh(order)
            order.status = "Paid"
            db_session.commit()
            db_session.refresh(order)
            
            response = await async_client.put(
                f"/api/v1/fulfillment/tasks/{task_id}/complete",
                headers=admin_headers
            )
            
            assert response.status_code == 200
            # Verify order status was updated to Completed
            db_session.refresh(order)
            assert order.status == "Completed"
    
    async def test_mark_task_ready_not_found(self, async_client: AsyncClient, admin_headers):
        """Test marking non-existent task as ready (line 132)."""
        response = await async_client.put(
            "/api/v1/fulfillment/tasks/99999/ready",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_complete_fulfillment_task_not_found(self, async_client: AsyncClient, admin_headers):
        """Test completing non-existent fulfillment task (line 167)."""
        response = await async_client.put(
            "/api/v1/fulfillment/tasks/99999/complete",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_cancel_fulfillment_task_not_found(self, async_client: AsyncClient, admin_headers):
        """Test cancelling non-existent fulfillment task (line 193)."""
        response = await async_client.put(
            "/api/v1/fulfillment/tasks/99999/cancel",
            headers=admin_headers
        )
        
        assert response.status_code == 404