"""
API tests for inventory endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_product


@pytest.mark.api
class TestInventoryEndpoints:
    """Test inventory API endpoints."""
    
    async def test_list_inventory_items(self, async_client: AsyncClient, admin_headers, test_store):
        """Test listing inventory items with store_id filter."""
        response = await async_client.get(
            f"/api/v1/inventory/items?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_list_inventory_items_with_product_filter(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test listing inventory items with product_id filter."""
        from domain.models.inventory import InventoryItem
        
        # Create inventory item
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        
        response = await async_client.get(
            f"/api/v1/inventory/items?product_id={test_product.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_list_inventory_items_without_filters(self, async_client: AsyncClient, admin_headers):
        """Test listing inventory items without any filters."""
        response = await async_client.get(
            "/api/v1/inventory/items",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_list_inventory_items_with_both_filters(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test listing inventory items with both store_id and product_id filters."""
        from domain.models.inventory import InventoryItem
        
        # Create inventory item
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        
        response = await async_client.get(
            f"/api/v1/inventory/items?store_id={test_store.id}&product_id={test_product.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_get_inventory_item(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test getting inventory item by ID."""
        from domain.models.inventory import InventoryItem
        
        # Create inventory item
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        response = await async_client.get(
            f"/api/v1/inventory/items/{item.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "id" in data or "data" in data
    
    async def test_get_inventory_item_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting non-existent inventory item."""
        response = await async_client.get(
            "/api/v1/inventory/items/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "NOT_FOUND"
    
    async def test_update_inventory_item(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test updating inventory item."""
        from domain.models.inventory import InventoryItem
        
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        response = await async_client.put(
            f"/api/v1/inventory/items/{item.id}",
            headers=admin_headers,
            json={
                "on_hand_qty": 150,
                "reorder_level": 20
            }
        )
        
        assert response.status_code == 200
    
    async def test_update_inventory_item_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating non-existent inventory item."""
        response = await async_client.put(
            "/api/v1/inventory/items/99999",
            headers=admin_headers,
            json={
                "on_hand_qty": 150,
                "reorder_level": 20
            }
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "NOT_FOUND"
    
    async def test_record_inventory_adjustment(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test recording inventory adjustment."""
        from domain.models.inventory import InventoryItem
        
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        response = await async_client.post(
            f"/api/v1/inventory/items/{item.id}/adjust",
            headers=admin_headers,
            json={
                "quantity_delta": 10,
                "reason": "Stock adjustment"
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_record_inventory_adjustment_not_found(self, async_client: AsyncClient, admin_headers):
        """Test recording inventory adjustment for non-existent item."""
        response = await async_client.post(
            "/api/v1/inventory/items/99999/adjust",
            headers=admin_headers,
            json={
                "quantity_delta": 10,
                "reason": "Stock adjustment"
            }
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "NOT_FOUND"
    
    async def test_list_inventory_movements(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test listing inventory movements with filters."""
        from datetime import datetime, timedelta
        
        # Test with product_id filter
        response = await async_client.get(
            f"/api/v1/inventory/movements?product_id={test_product.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        
        # Test with store_id filter
        response = await async_client.get(
            f"/api/v1/inventory/movements?store_id={test_store.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        
        # Test with date range filters
        start_date = (datetime.now() - timedelta(days=7)).isoformat()
        end_date = datetime.now().isoformat()
        response = await async_client.get(
            f"/api/v1/inventory/movements?store_id={test_store.id}&start_date={start_date}&end_date={end_date}",
            headers=admin_headers
        )
        assert response.status_code == 200
    
    async def test_list_inventory_movements_without_filters(self, async_client: AsyncClient, admin_headers):
        """Test listing inventory movements without any filters."""
        response = await async_client.get(
            "/api/v1/inventory/movements",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_list_inventory_movements_with_all_filters(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test listing inventory movements with all filters combined."""
        from datetime import datetime, timedelta
        
        start_date = (datetime.now() - timedelta(days=7)).isoformat()
        end_date = datetime.now().isoformat()
        
        response = await async_client.get(
            f"/api/v1/inventory/movements?product_id={test_product.id}&store_id={test_store.id}&start_date={start_date}&end_date={end_date}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_get_product_inventory(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test getting product inventory status (lines 110-112)."""
        response = await async_client.get(
            f"/api/v1/inventory/products/{test_product.id}/inventory?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 404]  # 404 if inventory item doesn't exist
    
    async def test_get_product_inventory_with_item(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test getting product inventory status when item exists."""
        from domain.models.inventory import InventoryItem
        
        # Create inventory item
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        response = await async_client.get(
            f"/api/v1/inventory/products/{test_product.id}/inventory?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data is not None
    
    async def test_get_product_inventory_with_cashier(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test getting product inventory status with cashier user (should work as it uses get_current_user)."""
        from domain.models.inventory import InventoryItem
        
        # Create inventory item
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        response = await async_client.get(
            f"/api/v1/inventory/products/{test_product.id}/inventory?store_id={test_store.id}",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data is not None
    
    async def test_list_inventory_items_unauthorized(self, async_client: AsyncClient, cashier_headers, test_store):
        """Test listing inventory items without admin access (should return 403)."""
        response = await async_client.get(
            f"/api/v1/inventory/items?store_id={test_store.id}",
            headers=cashier_headers
        )
        
        assert response.status_code == 403
    
    async def test_get_inventory_item_unauthorized(self, async_client: AsyncClient, cashier_headers):
        """Test getting inventory item without admin access (should return 403)."""
        response = await async_client.get(
            "/api/v1/inventory/items/1",
            headers=cashier_headers
        )
        
        assert response.status_code == 403
    
    async def test_update_inventory_item_unauthorized(self, async_client: AsyncClient, cashier_headers):
        """Test updating inventory item without admin access (should return 403)."""
        response = await async_client.put(
            "/api/v1/inventory/items/1",
            headers=cashier_headers,
            json={
                "on_hand_qty": 150
            }
        )
        
        assert response.status_code == 403
    
    async def test_record_inventory_adjustment_unauthorized(self, async_client: AsyncClient, cashier_headers):
        """Test recording inventory adjustment without admin access (should return 403)."""
        response = await async_client.post(
            "/api/v1/inventory/items/1/adjust",
            headers=cashier_headers,
            json={
                "quantity_delta": 10,
                "reason": "Stock adjustment"
            }
        )
        
        assert response.status_code == 403
    
    async def test_list_inventory_movements_unauthorized(self, async_client: AsyncClient, cashier_headers):
        """Test listing inventory movements without admin access (should return 403)."""
        response = await async_client.get(
            "/api/v1/inventory/movements",
            headers=cashier_headers
        )
        
        assert response.status_code == 403