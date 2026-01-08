"""
API tests for order endpoints.
"""
import pytest
from httpx import AsyncClient
from decimal import Decimal
from tests.fixtures.database import test_store, test_product, test_table


@pytest.mark.api
class TestOrderEndpoints:
    """Test order API endpoints."""
    
    async def test_create_order_walk_in(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test creating a walk-in order."""
        response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 2,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
        assert data["data"]["order_number"].startswith("ORD-")
        assert data["data"]["order_type"] == "walk-in"
    
    async def test_create_order_dine_in(self, async_client: AsyncClient, cashier_headers, test_store, test_product, test_table):
        """Test creating a dine-in order."""
        response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "dine-in",
                "table_id": test_table.id,
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["data"]["order_type"] == "dine-in"
        assert data["data"]["table_id"] == test_table.id
    
    async def test_create_order_takeaway(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test creating a takeaway order."""
        response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "takeaway",
                "customer_email": "customer@test.com",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["data"]["order_type"] == "takeaway"
        assert data["data"]["customer_email"] == "customer@test.com"
    
    async def test_create_order_invalid_product(self, async_client: AsyncClient, cashier_headers, test_store):
        """Test creating order with invalid product."""
        response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": 99999,  # Non-existent product
                        "quantity": 1,
                        "unit_price": 10.0
                    }
                ]
            }
        )
        
        assert response.status_code in [400, 404, 422]
    
    async def test_get_order(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test getting order by ID."""
        # First create an order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Get the order
        response = await async_client.get(
            f"/api/v1/orders/{order_id}",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert data["data"]["id"] == order_id
    
    async def test_list_orders(self, async_client: AsyncClient, cashier_headers, test_store):
        """Test listing orders."""
        response = await async_client.get(
            f"/api/v1/orders?store_id={test_store.id}",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data
    
    async def test_update_order_status(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test updating order status."""
        # Create order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Update status
        response = await async_client.put(
            f"/api/v1/orders/{order_id}/status",
            headers=admin_headers,
            json={"status": "Preparing"}
        )
        
        assert response.status_code in [200, 204]
    
    async def test_get_order_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test getting non-existent order."""
        response = await async_client.get(
            "/api/v1/orders/99999",
            headers=cashier_headers
        )
        
        assert response.status_code == 404
    
    async def test_create_order_empty_items(self, async_client: AsyncClient, cashier_headers, test_store):
        """Test creating order with empty items list."""
        response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": []
            }
        )
        
        assert response.status_code in [400, 422]
    
    async def test_create_order_invalid_table(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test creating dine-in order with invalid table."""
        response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "dine-in",
                "table_id": 99999,  # Non-existent table
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        
        assert response.status_code in [400, 404, 422]
    
    async def test_create_order_invalid_email(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test creating takeaway order with invalid email."""
        response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "takeaway",
                "customer_email": "invalid-email",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        
        assert response.status_code in [400, 422]
    
    async def test_update_order(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test updating order."""
        # Create order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Update order
        response = await async_client.put(
            f"/api/v1/orders/{order_id}",
            headers=cashier_headers,
            json={
                "customer_name": "John Doe",
                "customer_phone": "123-456-7890"
            }
        )
        
        assert response.status_code in [200, 204]
    
    async def test_update_order_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test updating non-existent order."""
        response = await async_client.put(
            "/api/v1/orders/99999",
            headers=cashier_headers,
            json={"customer_name": "Test"}
        )
        
        assert response.status_code == 404
    
    async def test_delete_order(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test deleting/cancelling order."""
        # Create order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Delete order
        response = await async_client.delete(
            f"/api/v1/orders/{order_id}",
            headers=cashier_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_delete_order_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test deleting non-existent order."""
        response = await async_client.delete(
            "/api/v1/orders/99999",
            headers=cashier_headers
        )
        
        assert response.status_code == 404
    
    async def test_get_order_status_history(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test getting order status history."""
        # Create order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Get status history
        response = await async_client.get(
            f"/api/v1/orders/{order_id}/status",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    async def test_list_orders_with_filters(self, async_client: AsyncClient, cashier_headers, test_store):
        """Test listing orders with filters."""
        # Filter by status
        response = await async_client.get(
            f"/api/v1/orders?store_id={test_store.id}&status=New",
            headers=cashier_headers
        )
        assert response.status_code == 200
        
        # Filter by order type
        response = await async_client.get(
            f"/api/v1/orders?store_id={test_store.id}&order_type=walk-in",
            headers=cashier_headers
        )
        assert response.status_code == 200
        
        # Test pagination
        response = await async_client.get(
            f"/api/v1/orders?store_id={test_store.id}&page=1&limit=10",
            headers=cashier_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "pagination" in data
    
    async def test_update_order_status_invalid(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test updating order status with invalid status."""
        # Create order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Try invalid status
        response = await async_client.put(
            f"/api/v1/orders/{order_id}/status",
            headers=admin_headers,
            json={"status": "InvalidStatus"}
        )
        
        # Should reject invalid status
        assert response.status_code in [400, 422]
    
    async def test_update_order_status_missing_field(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test updating order status without status field."""
        # Create order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Missing status field
        response = await async_client.put(
            f"/api/v1/orders/{order_id}/status",
            headers=admin_headers,
            json={}
        )
        
        assert response.status_code == 400
    
    async def test_create_order_payment(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test creating payment for an order via orders endpoint."""
        # Create order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Create payment
        response = await async_client.post(
            f"/api/v1/orders/{order_id}/payments",
            headers=cashier_headers,
            json={
                "method": "cash",
                "amount": float(test_product.base_price),
                "currency": "USD"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
    
    async def test_get_order_payments(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test getting payment history for an order."""
        # Create order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Create payment
        await async_client.post(
            f"/api/v1/orders/{order_id}/payments",
            headers=cashier_headers,
            json={
                "method": "cash",
                "amount": float(test_product.base_price)
            }
        )
        
        # Get payments
        response = await async_client.get(
            f"/api/v1/orders/{order_id}/payments",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
    
    async def test_create_order_payment_order_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test creating payment for non-existent order."""
        response = await async_client.post(
            "/api/v1/orders/99999/payments",
            headers=cashier_headers,
            json={
                "method": "cash",
                "amount": 50.00
            }
        )
        
        assert response.status_code in [400, 404]
    
    async def test_get_order_payments_order_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test getting payments for non-existent order."""
        response = await async_client.get(
            "/api/v1/orders/99999/payments",
            headers=cashier_headers
        )
        
        assert response.status_code == 404
    
    async def test_create_order_payment_invalid_data(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test creating payment with invalid data."""
        # Create order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1,
                        "unit_price": float(test_product.base_price)
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Try invalid payment (negative amount)
        response = await async_client.post(
            f"/api/v1/orders/{order_id}/payments",
            headers=cashier_headers,
            json={
                "method": "cash",
                "amount": -10.00  # Invalid
            }
        )
        
        assert response.status_code in [400, 422]
    
    async def test_create_order_payment_unauthorized(self, async_client: AsyncClient, test_store, test_product):
        """Test creating payment without authentication."""
        # Would need to create order first, but this tests unauthorized access
        response = await async_client.post(
            "/api/v1/orders/1/payments",
            json={
                "method": "cash",
                "amount": 50.00
            }
        )
        
        assert response.status_code == 401
    
    async def test_remove_order_item(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test removing item from order (lines 192-194)."""
        from domain.models.order import Order, OrderItem
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-REMOVE",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Add an item
        item = OrderItem(
            store_id=test_store.id,
            order_id=order.id,
            product_id=test_product.id,
            product_name_snapshot=test_product.name,
            quantity=1,
            unit_price=Decimal("50.00"),
            line_subtotal=Decimal("50.00"),
            line_total=Decimal("50.00")
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        response = await async_client.delete(
            f"/api/v1/orders/{order.id}/items/{item.id}",
            headers=cashier_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_update_item_status(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test updating order item status (lines 206-208)."""
        from domain.models.order import Order, OrderItem
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-STATUS",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Add an item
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
        db_session.refresh(item)
        
        response = await async_client.put(
            f"/api/v1/orders/{order.id}/items/{item.id}/status",
            headers=cashier_headers,
            json={"status": "ready_for_pickup"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or "id" in data
    
    async def test_list_orders_without_filters(self, async_client: AsyncClient, cashier_headers):
        """Test listing orders without any filters."""
        response = await async_client.get(
            "/api/v1/orders",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data
    
    async def test_list_orders_with_all_filters(self, async_client: AsyncClient, cashier_headers, test_store):
        """Test listing orders with all filters combined."""
        response = await async_client.get(
            f"/api/v1/orders?store_id={test_store.id}&status=New&order_type=walk-in&page=1&limit=10",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data
    
    async def test_list_orders_pagination_edge_cases(self, async_client: AsyncClient, cashier_headers, test_store):
        """Test listing orders with pagination edge cases."""
        # Test with page=1 and limit=1
        response = await async_client.get(
            f"/api/v1/orders?store_id={test_store.id}&page=1&limit=1",
            headers=cashier_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "pagination" in data
        assert data["pagination"]["limit"] == 1
        
        # Test with large limit
        response = await async_client.get(
            f"/api/v1/orders?store_id={test_store.id}&page=1&limit=100",
            headers=cashier_headers
        )
        assert response.status_code == 200
    
    async def test_update_order_status_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating status of non-existent order."""
        response = await async_client.put(
            "/api/v1/orders/99999/status",
            headers=admin_headers,
            json={"status": "Preparing"}
        )
        
        assert response.status_code == 404
    
    async def test_update_item_status_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test updating status of non-existent order item via orders endpoint."""
        response = await async_client.put(
            "/api/v1/orders/99999/items/99999/status",
            headers=cashier_headers,
            json={"status": "ready_for_pickup"}
        )
        
        assert response.status_code == 404
    
    async def test_remove_order_item_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test removing non-existent item from order."""
        response = await async_client.delete(
            "/api/v1/orders/99999/items/99999",
            headers=cashier_headers
        )
        
        assert response.status_code == 404
    
    async def test_add_order_items_invalid_data(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test adding items to order with invalid data."""
        from domain.models.order import Order
        from decimal import Decimal
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-INVALID",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Try with invalid product_id
        response = await async_client.post(
            f"/api/v1/orders/{order.id}/items",
            headers=cashier_headers,
            json=[
                {
                    "product_id": 99999,  # Non-existent product
                    "quantity": 1,
                    "options": []
                }
            ]
        )
        
        assert response.status_code in [400, 404, 422]
    
    async def test_add_order_items_empty_list(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test adding empty items list to order."""
        from domain.models.order import Order
        from decimal import Decimal
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-EMPTY",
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
            f"/api/v1/orders/{order.id}/items",
            headers=cashier_headers,
            json=[]
        )
        
        # Should either accept empty list or reject it
        assert response.status_code in [200, 400, 422]
    
    async def test_add_order_items_success(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test successfully adding items to order (covers line 181 return statement)."""
        from domain.models.order import Order
        from decimal import Decimal
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-SUCCESS",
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
            f"/api/v1/orders/{order.id}/items",
            headers=cashier_headers,
            json=[
                {
                    "product_id": test_product.id,
                    "quantity": 1,
                    "options": []
                }
            ]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "id" in data or "data" in data
    
    async def test_get_order_items_success(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test successfully getting order items (covers lines 218-220)."""
        from domain.models.order import Order, OrderItem
        from decimal import Decimal
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-ITEMS",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.flush()
        
        item = OrderItem(
            store_id=test_store.id,
            order_id=order.id,
            product_id=test_product.id,
            product_name_snapshot=test_product.name,
            unit_price=test_product.base_price,
            quantity=1,
            line_subtotal=Decimal("10.00"),
            line_total=Decimal("10.00"),
            status="pending"
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(order)
        
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/items",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    async def test_create_order_unauthorized(self, async_client: AsyncClient, test_store, test_product):
        """Test creating order without authentication."""
        response = await async_client.post(
            "/api/v1/orders",
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1
                    }
                ]
            }
        )
        
        assert response.status_code == 401
    
    async def test_list_orders_unauthorized(self, async_client: AsyncClient):
        """Test listing orders without authentication."""
        response = await async_client.get("/api/v1/orders")
        
        assert response.status_code == 401
    
    async def test_get_order_unauthorized(self, async_client: AsyncClient):
        """Test getting order without authentication."""
        response = await async_client.get("/api/v1/orders/1")
        
        assert response.status_code == 401
    
    async def test_update_order_unauthorized(self, async_client: AsyncClient):
        """Test updating order without authentication."""
        response = await async_client.put(
            "/api/v1/orders/1",
            json={"customer_name": "Test"}
        )
        
        assert response.status_code == 401
    
    async def test_delete_order_unauthorized(self, async_client: AsyncClient):
        """Test deleting order without authentication."""
        response = await async_client.delete("/api/v1/orders/1")
        
        assert response.status_code == 401
    
    async def test_get_order_status_history_unauthorized(self, async_client: AsyncClient):
        """Test getting order status history without authentication."""
        response = await async_client.get("/api/v1/orders/1/status")
        
        assert response.status_code == 401
    
    async def test_get_order_items_unauthorized(self, async_client: AsyncClient):
        """Test getting order items without authentication."""
        response = await async_client.get("/api/v1/orders/1/items")
        
        assert response.status_code == 401
    
    async def test_add_order_items_unauthorized(self, async_client: AsyncClient, test_product):
        """Test adding items to order without authentication."""
        response = await async_client.post(
            "/api/v1/orders/1/items",
            json=[
                {
                    "product_id": test_product.id,
                    "quantity": 1,
                    "options": []
                }
            ]
        )
        
        assert response.status_code == 401
    
    async def test_remove_order_item_unauthorized(self, async_client: AsyncClient):
        """Test removing order item without authentication."""
        response = await async_client.delete("/api/v1/orders/1/items/1")
        
        assert response.status_code == 401
    
    async def test_update_item_status_unauthorized(self, async_client: AsyncClient):
        """Test updating item status without authentication."""
        response = await async_client.put(
            "/api/v1/orders/1/items/1/status",
            json={"status": "ready_for_pickup"}
        )
        
        assert response.status_code == 401
    
    async def test_update_order_status_unauthorized(self, async_client: AsyncClient):
        """Test updating order status without authentication."""
        response = await async_client.put(
            "/api/v1/orders/1/status",
            json={"status": "Preparing"}
        )
        
        assert response.status_code == 401
    
    async def test_get_order_payments_unauthorized(self, async_client: AsyncClient):
        """Test getting order payments without authentication."""
        response = await async_client.get("/api/v1/orders/1/payments")
        
        assert response.status_code == 401
    
    async def test_create_order_payment_missing_fields(self, async_client: AsyncClient, cashier_headers, test_store, test_product):
        """Test creating payment with missing required fields."""
        # Create order
        create_response = await async_client.post(
            "/api/v1/orders",
            headers=cashier_headers,
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 1
                    }
                ],
                "ignore_store_hours": True
            }
        )
        order_id = create_response.json()["data"]["id"]
        
        # Try without method
        response = await async_client.post(
            f"/api/v1/orders/{order_id}/payments",
            headers=cashier_headers,
            json={
                "amount": 50.00
            }
        )
        
        assert response.status_code in [400, 422]
        
        # Try without amount
        response = await async_client.post(
            f"/api/v1/orders/{order_id}/payments",
            headers=cashier_headers,
            json={
                "method": "cash"
            }
        )
        
        assert response.status_code in [400, 422]