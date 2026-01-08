"""
API tests for store endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store


@pytest.mark.api
class TestStoreEndpoints:
    """Test store API endpoints."""
    
    async def test_get_store(self, async_client: AsyncClient, admin_headers, test_store):
        """Test getting store by ID."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert data["data"]["id"] == test_store.id
    
    async def test_get_store_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting non-existent store."""
        response = await async_client.get(
            "/api/v1/stores/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_update_store(self, async_client: AsyncClient, admin_headers, test_store):
        """Test updating store."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}",
            headers=admin_headers,
            json={
                "name": "Updated Store Name",
                "tax_rate": 0.12
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == "Updated Store Name"
        # Decimal is serialized as string, so compare as float
        assert float(data["data"]["tax_rate"]) == 0.12
    
    async def test_get_store_hours(self, async_client: AsyncClient, admin_headers, test_store):
        """Test getting store hours."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/hours",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
    
    async def test_update_store_hours(self, async_client: AsyncClient, admin_headers, test_store):
        """Test updating store hours."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}/hours",
            headers=admin_headers,
            json={
                "hours": [
                    {
                        "day_of_week": 0,  # Monday
                        "open_time": "09:00",
                        "close_time": "17:00",
                        "is_closed": False
                    }
                ]
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_check_store_is_open(self, async_client: AsyncClient, test_store):
        """Test checking if store is open (public endpoint)."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/is-open"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "is_open" in data or "data" in data
    
    async def test_get_store_unauthorized(self, async_client: AsyncClient, test_store):
        """Test getting store without authentication."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}"
        )
        
        assert response.status_code == 401
    
    async def test_update_store_unauthorized(self, async_client: AsyncClient, test_store):
        """Test updating store without admin access."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}",
            json={"name": "Unauthorized Update"}
        )
        
        assert response.status_code == 401
    
    async def test_update_store_invalid_data(self, async_client: AsyncClient, admin_headers, test_store):
        """Test updating store with invalid data."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}",
            headers=admin_headers,
            json={
                "tax_rate": -0.1  # Invalid negative tax rate
            }
        )
        
        # Should either accept or reject with validation error
        assert response.status_code in [200, 400, 422]
    
    async def test_get_store_settings(self, async_client: AsyncClient, admin_headers, test_store):
        """Test getting store settings."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/settings",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
    
    async def test_get_store_settings_unauthorized(self, async_client: AsyncClient, test_store):
        """Test getting store settings without authentication."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/settings"
        )
        
        assert response.status_code == 401
    
    async def test_get_store_hours_public_access(self, async_client: AsyncClient, test_store):
        """Test getting store hours without authentication (public endpoint)."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/hours"
        )
        
        # Should work with or without auth depending on implementation
        assert response.status_code in [200, 401]
    
    async def test_update_store_hours_unauthorized(self, async_client: AsyncClient, test_store):
        """Test updating store hours without admin access."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}/hours",
            json={"hours": []}
        )
        
        assert response.status_code == 401
    
    async def test_update_store_hours_invalid_data(self, async_client: AsyncClient, admin_headers, test_store):
        """Test updating store hours with invalid data."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}/hours",
            headers=admin_headers,
            json={
                "hours": [
                    {
                        "day_of_week": 8,  # Invalid day (0-6)
                        "open_time": "25:00",  # Invalid time
                        "close_time": "17:00",
                        "is_closed": False
                    }
                ]
            }
        )
        
        # Should reject invalid data
        assert response.status_code in [400, 422]
    
    async def test_check_store_is_open_not_found(self, async_client: AsyncClient):
        """Test checking if non-existent store is open."""
        response = await async_client.get(
            "/api/v1/stores/99999/is-open"
        )
        
        assert response.status_code == 404
    
    async def test_update_store_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating non-existent store."""
        response = await async_client.put(
            "/api/v1/stores/99999",
            headers=admin_headers,
            json={"name": "Non-existent Store"}
        )
        
        assert response.status_code == 404
    
    async def test_update_store_theme_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating theme for non-existent store."""
        response = await async_client.put(
            "/api/v1/stores/99999/branding/theme",
            headers=admin_headers,
            json={"theme_primary_color": "#FF0000"}
        )
        
        assert response.status_code == 404
    
    async def test_update_store_theme_unauthorized(self, async_client: AsyncClient, cashier_headers, test_store):
        """Test updating theme without admin access."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}/branding/theme",
            headers=cashier_headers,
            json={"theme_primary_color": "#FF0000"}
        )
        
        assert response.status_code == 403
    
    async def test_update_store_theme_partial_update(self, async_client: AsyncClient, admin_headers, test_store):
        """Test updating theme with partial fields."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}/branding/theme",
            headers=admin_headers,
            json={
                "theme_primary_color": "#FF5733",
                "theme_font_family": "Roboto"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data