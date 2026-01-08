"""
API tests for discount endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store
from decimal import Decimal
from datetime import datetime, timedelta, timezone


@pytest.mark.api
class TestDiscountEndpoints:
    """Test discount API endpoints."""
    
    async def test_list_discounts(self, async_client: AsyncClient, admin_headers, test_store):
        """Test listing discounts."""
        response = await async_client.get(
            f"/api/v1/discounts?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
    
    async def test_get_discount(self, async_client: AsyncClient, admin_headers, test_store):
        """Test getting discount by ID."""
        # First create a discount
        create_response = await async_client.post(
            "/api/v1/discounts",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "Test Discount",
                "type": "percent",
                "value": 10.0,
                "is_active": True
            }
        )
        discount_id = create_response.json()["data"]["id"]
        
        # Get the discount
        response = await async_client.get(
            f"/api/v1/discounts/{discount_id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert data["data"]["id"] == discount_id
    
    async def test_create_discount_percent(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating percentage discount."""
        response = await async_client.post(
            "/api/v1/discounts",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "10% Off",
                "type": "percent",
                "value": 10.0,
                "is_active": True
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
        assert data["data"]["type"] == "percent"
        # Decimal is serialized as string, so compare as float
        assert float(data["data"]["value"]) == 10.0
    
    async def test_create_discount_fixed(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating fixed discount."""
        response = await async_client.post(
            "/api/v1/discounts",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "$5 Off",
                "type": "fixed",
                "value": 5.0,
                "is_active": True
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["data"]["type"] == "fixed"
    
    async def test_create_discount_invalid_type(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating discount with invalid type."""
        response = await async_client.post(
            "/api/v1/discounts",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "Invalid",
                "type": "invalid",
                "value": 10.0
            }
        )
        
        assert response.status_code in [400, 422]
    
    async def test_update_discount(self, async_client: AsyncClient, admin_headers, test_store):
        """Test updating discount."""
        # Create discount
        create_response = await async_client.post(
            "/api/v1/discounts",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "Original",
                "type": "percent",
                "value": 10.0
            }
        )
        discount_id = create_response.json()["data"]["id"]
        
        # Update discount
        response = await async_client.put(
            f"/api/v1/discounts/{discount_id}",
            headers=admin_headers,
            json={
                "name": "Updated Discount",
                "value": 15.0
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == "Updated Discount"
    
    async def test_delete_discount(self, async_client: AsyncClient, admin_headers, test_store):
        """Test deleting discount."""
        # Create discount
        create_response = await async_client.post(
            "/api/v1/discounts",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "To Delete",
                "type": "percent",
                "value": 10.0
            }
        )
        discount_id = create_response.json()["data"]["id"]
        
        # Delete discount
        response = await async_client.delete(
            f"/api/v1/discounts/{discount_id}",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_create_discount_with_targets(self, async_client: AsyncClient, admin_headers, test_store, test_product, test_category):
        """Test creating discount with targets (line 32)."""
        response = await async_client.post(
            "/api/v1/discounts",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "Product Discount",
                "type": "percent",
                "value": 15.0,
                "is_active": True,
                "targets": [
                    {
                        "target_type": "product",
                        "target_id": test_product.id
                    }
                ]
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
    
    async def test_get_discount_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting non-existent discount."""
        response = await async_client.get(
            "/api/v1/discounts/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_update_discount_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating non-existent discount."""
        response = await async_client.put(
            "/api/v1/discounts/99999",
            headers=admin_headers,
            json={
                "name": "Updated"
            }
        )
        
        assert response.status_code == 404
    
    async def test_delete_discount_not_found(self, async_client: AsyncClient, admin_headers):
        """Test deleting non-existent discount."""
        response = await async_client.delete(
            "/api/v1/discounts/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_list_discounts_unauthorized(self, async_client: AsyncClient, test_store):
        """Test listing discounts without authentication."""
        response = await async_client.get(
            f"/api/v1/discounts?store_id={test_store.id}"
        )
        
        assert response.status_code == 401
    
    async def test_get_discount_unauthorized(self, async_client: AsyncClient):
        """Test getting discount without authentication."""
        response = await async_client.get("/api/v1/discounts/1")
        
        assert response.status_code == 401
    
    async def test_create_discount_unauthorized(self, async_client: AsyncClient, test_store):
        """Test creating discount without admin access."""
        response = await async_client.post(
            "/api/v1/discounts",
            json={
                "store_id": test_store.id,
                "name": "Unauthorized Discount",
                "type": "percent",
                "value": 10.0
            }
        )
        
        assert response.status_code in [401, 403]
    
    async def test_update_discount_unauthorized(self, async_client: AsyncClient):
        """Test updating discount without admin access."""
        response = await async_client.put(
            "/api/v1/discounts/1",
            json={"name": "Updated"}
        )
        
        assert response.status_code in [401, 403]
    
    async def test_delete_discount_unauthorized(self, async_client: AsyncClient):
        """Test deleting discount without admin access."""
        response = await async_client.delete("/api/v1/discounts/1")
        
        assert response.status_code in [401, 403]
    
    async def test_list_discounts_with_filters(self, async_client: AsyncClient, admin_headers, test_store):
        """Test listing discounts with is_active filter."""
        # Test with is_active=true
        response = await async_client.get(
            f"/api/v1/discounts?store_id={test_store.id}&is_active=true",
            headers=admin_headers
        )
        assert response.status_code == 200
        
        # Test with is_active=false
        response = await async_client.get(
            f"/api/v1/discounts?store_id={test_store.id}&is_active=false",
            headers=admin_headers
        )
        assert response.status_code == 200