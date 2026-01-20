"""
API tests for BackOfHouse endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_product


@pytest.mark.api
class TestBackOfHouseEndpoints:
    """Test BackOfHouse API endpoints."""

    async def test_list_backofhouse_items(self, async_client: AsyncClient, admin_headers, test_store):
        """Test listing back-of-house items with store_id filter."""
        response = await async_client.get(
            f"/api/v1/backofhouse/items?store_id={test_store.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data

    async def test_list_backofhouse_items_with_product_filter(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test listing back-of-house items with product_id filter."""
        from domain.models.backofhouse import BackOfHouseItem
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        response = await async_client.get(
            f"/api/v1/backofhouse/items?product_id={test_product.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data

    async def test_list_backofhouse_items_without_filters(self, async_client: AsyncClient, admin_headers):
        """Test listing back-of-house items without any filters."""
        response = await async_client.get(
            "/api/v1/backofhouse/items",
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data

    async def test_list_backofhouse_items_with_both_filters(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test listing back-of-house items with both store_id and product_id filters."""
        from domain.models.backofhouse import BackOfHouseItem
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        response = await async_client.get(
            f"/api/v1/backofhouse/items?store_id={test_store.id}&product_id={test_product.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data

    async def test_get_backofhouse_item(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test getting back-of-house item by ID."""
        from domain.models.backofhouse import BackOfHouseItem
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        response = await async_client.get(
            f"/api/v1/backofhouse/items/{item.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "id" in data or "data" in data

    async def test_get_backofhouse_item_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting non-existent back-of-house item."""
        response = await async_client.get(
            "/api/v1/backofhouse/items/99999",
            headers=admin_headers
        )
        assert response.status_code == 404
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "NOT_FOUND"

    async def test_update_backofhouse_item(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test updating back-of-house item."""
        from domain.models.backofhouse import BackOfHouseItem
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        response = await async_client.put(
            f"/api/v1/backofhouse/items/{item.id}",
            headers=admin_headers,
            json={"on_hand_qty": 150, "reorder_level": 20}
        )
        assert response.status_code == 200

    async def test_update_backofhouse_item_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating non-existent back-of-house item."""
        response = await async_client.put(
            "/api/v1/backofhouse/items/99999",
            headers=admin_headers,
            json={"on_hand_qty": 150, "reorder_level": 20}
        )
        assert response.status_code == 404
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "NOT_FOUND"

    async def test_record_backofhouse_adjustment(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test recording back-of-house adjustment."""
        from domain.models.backofhouse import BackOfHouseItem
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        response = await async_client.post(
            f"/api/v1/backofhouse/items/{item.id}/adjust",
            headers=admin_headers,
            json={"quantity_delta": 10, "reason": "Stock adjustment"}
        )
        assert response.status_code in [200, 201]

    async def test_record_backofhouse_adjustment_not_found(self, async_client: AsyncClient, admin_headers):
        """Test recording back-of-house adjustment for non-existent item."""
        response = await async_client.post(
            "/api/v1/backofhouse/items/99999/adjust",
            headers=admin_headers,
            json={"quantity_delta": 10, "reason": "Stock adjustment"}
        )
        assert response.status_code == 404
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "NOT_FOUND"

    async def test_list_backofhouse_movements(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test listing back-of-house movements with filters."""
        from datetime import datetime, timedelta
        response = await async_client.get(
            f"/api/v1/backofhouse/movements?product_id={test_product.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        response = await async_client.get(
            f"/api/v1/backofhouse/movements?store_id={test_store.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        start_date = (datetime.now() - timedelta(days=7)).isoformat()
        end_date = datetime.now().isoformat()
        response = await async_client.get(
            f"/api/v1/backofhouse/movements?store_id={test_store.id}&start_date={start_date}&end_date={end_date}",
            headers=admin_headers
        )
        assert response.status_code == 200

    async def test_list_backofhouse_movements_without_filters(self, async_client: AsyncClient, admin_headers):
        """Test listing back-of-house movements without any filters."""
        response = await async_client.get(
            "/api/v1/backofhouse/movements",
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data

    async def test_list_backofhouse_movements_with_all_filters(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test listing back-of-house movements with all filters combined."""
        from datetime import datetime, timedelta
        start_date = (datetime.now() - timedelta(days=7)).isoformat()
        end_date = datetime.now().isoformat()
        response = await async_client.get(
            f"/api/v1/backofhouse/movements?product_id={test_product.id}&store_id={test_store.id}&start_date={start_date}&end_date={end_date}",
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data

    async def test_get_product_stock(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test getting product stock status."""
        response = await async_client.get(
            f"/api/v1/backofhouse/products/{test_product.id}/stock?store_id={test_store.id}",
            headers=admin_headers
        )
        assert response.status_code in [200, 404]

    async def test_get_product_stock_with_item(self, async_client: AsyncClient, admin_headers, db_session, test_store, test_product):
        """Test getting product stock status when item exists."""
        from domain.models.backofhouse import BackOfHouseItem
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        response = await async_client.get(
            f"/api/v1/backofhouse/products/{test_product.id}/stock?store_id={test_store.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data is not None

    async def test_get_product_stock_with_cashier(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test getting product stock status with cashier user."""
        from domain.models.backofhouse import BackOfHouseItem
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        response = await async_client.get(
            f"/api/v1/backofhouse/products/{test_product.id}/stock?store_id={test_store.id}",
            headers=cashier_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data is not None

    async def test_list_backofhouse_items_unauthorized(self, async_client: AsyncClient, cashier_headers, test_store):
        """Test listing back-of-house items without admin access (should return 403)."""
        response = await async_client.get(
            f"/api/v1/backofhouse/items?store_id={test_store.id}",
            headers=cashier_headers
        )
        assert response.status_code == 403

    async def test_get_backofhouse_item_unauthorized(self, async_client: AsyncClient, cashier_headers):
        """Test getting back-of-house item without admin access (should return 403)."""
        response = await async_client.get(
            "/api/v1/backofhouse/items/1",
            headers=cashier_headers
        )
        assert response.status_code == 403

    async def test_update_backofhouse_item_unauthorized(self, async_client: AsyncClient, cashier_headers):
        """Test updating back-of-house item without admin access (should return 403)."""
        response = await async_client.put(
            "/api/v1/backofhouse/items/1",
            headers=cashier_headers,
            json={"on_hand_qty": 150}
        )
        assert response.status_code == 403

    async def test_record_backofhouse_adjustment_unauthorized(self, async_client: AsyncClient, cashier_headers):
        """Test recording back-of-house adjustment without admin access (should return 403)."""
        response = await async_client.post(
            "/api/v1/backofhouse/items/1/adjust",
            headers=cashier_headers,
            json={"quantity_delta": 10, "reason": "Stock adjustment"}
        )
        assert response.status_code == 403

    async def test_list_backofhouse_movements_unauthorized(self, async_client: AsyncClient, cashier_headers):
        """Test listing back-of-house movements without admin access (should return 403)."""
        response = await async_client.get(
            "/api/v1/backofhouse/movements",
            headers=cashier_headers
        )
        assert response.status_code == 403
