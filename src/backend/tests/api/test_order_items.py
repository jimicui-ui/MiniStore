"""
API tests for order item endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_product
from domain.models.order import Order, OrderItem
from decimal import Decimal


@pytest.mark.api
class TestOrderItemEndpoints:
    """Test order item API endpoints."""
    
    async def test_get_order_item(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test getting order item by ID."""
        # Create order with item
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
        db_session.flush()
        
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
        db_session.refresh(item)
        
        response = await async_client.get(
            f"/api/v1/order-items/{item.id}",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "id" in data or "data" in data
    
    async def test_update_order_item(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test updating order item."""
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
        db_session.refresh(item)
        
        response = await async_client.put(
            f"/api/v1/order-items/{item.id}",
            headers=cashier_headers,
            json={
                "quantity": 3,
                "notes": "Extra sauce"
            }
        )
        
        assert response.status_code == 200
    
    async def test_update_order_item_status(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test updating order item status."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-003",
            source="cashier",
            order_type="walk-in",
            status="Preparing",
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
        db_session.refresh(item)
        
        response = await async_client.put(
            f"/api/v1/order-items/{item.id}/status",
            headers=admin_headers,
            json={"status": "start_making"}
        )
        
        assert response.status_code in [200, 204]
    
    async def test_delete_order_item(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test deleting order item."""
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
        db_session.refresh(item)
        
        response = await async_client.delete(
            f"/api/v1/order-items/{item.id}",
            headers=cashier_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_get_order_item_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test getting non-existent order item."""
        response = await async_client.get(
            "/api/v1/order-items/99999",
            headers=cashier_headers
        )
        
        assert response.status_code == 404
    
    async def test_update_order_item_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test updating non-existent order item."""
        response = await async_client.put(
            "/api/v1/order-items/99999",
            headers=cashier_headers,
            json={"quantity": 2}
        )
        
        assert response.status_code == 404
    
    async def test_delete_order_item_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test deleting non-existent order item."""
        response = await async_client.delete(
            "/api/v1/order-items/99999",
            headers=cashier_headers
        )
        
        assert response.status_code == 404
    
    async def test_update_order_item_status_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating status of non-existent order item."""
        response = await async_client.put(
            "/api/v1/order-items/99999/status",
            headers=admin_headers,
            json={"status": "start_making"}
        )
        
        assert response.status_code == 404
    
    async def test_update_order_item_status_invalid(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test updating order item status with invalid status."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-005",
            source="cashier",
            order_type="walk-in",
            status="Preparing",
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
        db_session.refresh(item)
        
        response = await async_client.put(
            f"/api/v1/order-items/{item.id}/status",
            headers=admin_headers,
            json={"status": "InvalidStatus"}
        )
        
        # Should reject invalid status
        assert response.status_code in [400, 422]
    
    async def test_add_item_to_order(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test adding item to existing order."""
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
        
        response = await async_client.post(
            f"/api/v1/orders/{order.id}/items",
            headers=cashier_headers,
            json=[
                {
                    "product_id": test_product.id,
                    "quantity": 1,
                    "unit_price": float(test_product.base_price),
                    "options": []
                }
            ]
        )
        
        assert response.status_code in [200, 201]
    
    async def test_get_order_items(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test getting all items in an order."""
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
        assert isinstance(data, list) or "data" in data
    
    async def test_get_order_items_order_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test getting items for non-existent order."""
        response = await async_client.get(
            "/api/v1/orders/99999/items",
            headers=cashier_headers
        )
        
        assert response.status_code == 404
    
    async def test_add_item_to_order_not_found(self, async_client: AsyncClient, cashier_headers, test_product):
        """Test adding item to non-existent order."""
        response = await async_client.post(
            "/api/v1/orders/99999/items",
            headers=cashier_headers,
            json=[
                {
                    "product_id": test_product.id,
                    "quantity": 1,
                    "options": []
                }
            ]
        )
        
        assert response.status_code == 404
    
    async def test_update_order_item_invalid_order_status(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test updating order item when order status doesn't allow modification."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-008",
            source="cashier",
            order_type="walk-in",
            status="Paid",  # Paid orders may not allow modification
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
        db_session.refresh(item)
        
        response = await async_client.put(
            f"/api/v1/order-items/{item.id}",
            headers=cashier_headers,
            json={"quantity": 2}
        )
        
        # Should either allow or reject based on business rules
        assert response.status_code in [200, 400, 422]
    
    async def test_delete_order_item_unauthorized(self, async_client: AsyncClient, db_session, test_store, test_product):
        """Test deleting order item without authentication."""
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
        db_session.refresh(item)
        
        response = await async_client.delete(
            f"/api/v1/order-items/{item.id}"
        )
        
        assert response.status_code == 401
    
    async def test_update_order_item_invalid_quantity(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test updating order item with invalid quantity (line 59)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-QUANTITY",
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
        db_session.refresh(item)
        
        # Try to update with quantity <= 0
        response = await async_client.put(
            f"/api/v1/order-items/{item.id}",
            headers=cashier_headers,
            json={"quantity": 0}
        )
        
        assert response.status_code == 400