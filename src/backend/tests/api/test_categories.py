"""
API tests for category endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_category


@pytest.mark.api
class TestCategoryEndpoints:
    """Test category API endpoints."""
    
    async def test_list_categories(self, async_client: AsyncClient, admin_headers, test_store, test_category):
        """Test listing categories."""
        response = await async_client.get(
            f"/api/v1/categories?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
    
    async def test_get_category(self, async_client: AsyncClient, admin_headers, test_category):
        """Test getting category by ID."""
        response = await async_client.get(
            f"/api/v1/categories/{test_category.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert data["data"]["id"] == test_category.id
    
    async def test_create_category(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating a category."""
        response = await async_client.post(
            "/api/v1/categories",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "New Category",
                "sort_order": 1,
                "is_active": True
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
        assert data["data"]["name"] == "New Category"
    
    async def test_update_category(self, async_client: AsyncClient, admin_headers, test_category):
        """Test updating category."""
        response = await async_client.put(
            f"/api/v1/categories/{test_category.id}",
            headers=admin_headers,
            json={
                "name": "Updated Category Name"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == "Updated Category Name"
    
    async def test_delete_category(self, async_client: AsyncClient, admin_headers, test_category):
        """Test deleting category."""
        response = await async_client.delete(
            f"/api/v1/categories/{test_category.id}",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_get_category_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting non-existent category."""
        response = await async_client.get(
            "/api/v1/categories/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_update_category_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating non-existent category."""
        response = await async_client.put(
            "/api/v1/categories/99999",
            headers=admin_headers,
            json={"name": "Non-existent Category"}
        )
        
        assert response.status_code == 404
    
    async def test_delete_category_not_found(self, async_client: AsyncClient, admin_headers):
        """Test deleting non-existent category."""
        response = await async_client.delete(
            "/api/v1/categories/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_create_category_unauthorized(self, async_client: AsyncClient, test_store):
        """Test creating category without authentication."""
        response = await async_client.post(
            "/api/v1/categories",
            json={
                "store_id": test_store.id,
                "name": "Unauthorized Category"
            }
        )
        
        assert response.status_code == 401
    
    async def test_list_categories_with_filters(self, async_client: AsyncClient, admin_headers, test_store, test_category):
        """Test listing categories with various filters."""
        # Test with is_active filter
        response = await async_client.get(
            f"/api/v1/categories?store_id={test_store.id}&is_active=true",
            headers=admin_headers
        )
        assert response.status_code == 200
        
        # Test with language filter
        response = await async_client.get(
            f"/api/v1/categories?store_id={test_store.id}&language=en",
            headers=admin_headers
        )
        assert response.status_code == 200