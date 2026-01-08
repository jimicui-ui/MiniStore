"""
API tests for table management endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_table


@pytest.mark.api
class TestTableEndpoints:
    """Test table API endpoints."""
    
    async def test_list_tables(self, async_client: AsyncClient, admin_headers, test_store, test_table):
        """Test listing tables."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/tables",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
    
    async def test_get_table(self, async_client: AsyncClient, admin_headers, test_table):
        """Test getting table by ID."""
        response = await async_client.get(
            f"/api/v1/tables/{test_table.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert data["data"]["id"] == test_table.id
    
    async def test_create_table(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating a table."""
        response = await async_client.post(
            f"/api/v1/stores/{test_store.id}/tables",
            headers=admin_headers,
            json={
                "name_or_number": "Table 10",
                "area": "Main Dining",
                "capacity": 4,
                "is_active": True
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
        assert data["data"]["name_or_number"] == "Table 10"
    
    async def test_update_table(self, async_client: AsyncClient, admin_headers, test_table):
        """Test updating table."""
        response = await async_client.put(
            f"/api/v1/tables/{test_table.id}",
            headers=admin_headers,
            json={
                "name_or_number": "Updated Table",
                "capacity": 6
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name_or_number"] == "Updated Table"
    
    async def test_delete_table(self, async_client: AsyncClient, admin_headers, test_table):
        """Test deleting table."""
        response = await async_client.delete(
            f"/api/v1/tables/{test_table.id}",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_get_table_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting non-existent table."""
        response = await async_client.get(
            "/api/v1/tables/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_update_table_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating non-existent table."""
        response = await async_client.put(
            "/api/v1/tables/99999",
            headers=admin_headers,
            json={"name_or_number": "Non-existent Table"}
        )
        
        assert response.status_code == 404
    
    async def test_delete_table_not_found(self, async_client: AsyncClient, admin_headers):
        """Test deleting non-existent table."""
        response = await async_client.delete(
            "/api/v1/tables/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_create_table_unauthorized(self, async_client: AsyncClient, test_store):
        """Test creating table without admin access."""
        response = await async_client.post(
            f"/api/v1/stores/{test_store.id}/tables",
            json={
                "name_or_number": "Unauthorized Table"
            }
        )
        
        assert response.status_code == 401
    
    async def test_list_tables_with_filters(self, async_client: AsyncClient, admin_headers, test_store, test_table):
        """Test listing tables with is_active filter."""
        # Test with is_active=true
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/tables?is_active=true",
            headers=admin_headers
        )
        assert response.status_code == 200
        
        # Test with is_active=false
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/tables?is_active=false",
            headers=admin_headers
        )
        assert response.status_code == 200
    
    async def test_list_tables_unauthorized(self, async_client: AsyncClient, test_store):
        """Test listing tables without authentication."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/tables"
        )
        
        assert response.status_code == 401