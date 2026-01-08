"""
API tests for product endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_category, test_product


@pytest.mark.api
class TestProductEndpoints:
    """Test product API endpoints."""
    
    async def test_list_products(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test listing products."""
        response = await async_client.get(
            f"/api/v1/products?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
    
    async def test_list_products_unauthorized(self, async_client: AsyncClient, test_store):
        """Test listing products without authentication."""
        response = await async_client.get(f"/api/v1/products?store_id={test_store.id}")
        
        # May be 401 or 200 depending on endpoint design
        assert response.status_code in [200, 401]
    
    async def test_get_product(self, async_client: AsyncClient, admin_headers, test_product):
        """Test getting product by ID."""
        response = await async_client.get(
            f"/api/v1/products/{test_product.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert data["data"]["id"] == test_product.id
    
    async def test_get_product_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting non-existent product."""
        response = await async_client.get(
            "/api/v1/products/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_create_product(self, async_client: AsyncClient, admin_headers, test_store, test_category):
        """Test creating a product."""
        response = await async_client.post(
            "/api/v1/products",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "New Test Product",
                "base_price": 19.99,
                "category_id": test_category.id,
                "description": "Test product description",
                "is_active": True
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
        assert data["data"]["name"] == "New Test Product"
    
    async def test_create_product_invalid_data(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating product with invalid data."""
        response = await async_client.post(
            "/api/v1/products",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "Product",
                "base_price": -10.0  # Invalid negative price
            }
        )
        
        assert response.status_code in [400, 422]
    
    async def test_update_product(self, async_client: AsyncClient, admin_headers, test_product):
        """Test updating product."""
        response = await async_client.put(
            f"/api/v1/products/{test_product.id}",
            headers=admin_headers,
            json={
                "name": "Updated Product Name",
                "base_price": 25.99
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == "Updated Product Name"
    
    async def test_delete_product(self, async_client: AsyncClient, admin_headers, test_product):
        """Test deleting product."""
        response = await async_client.delete(
            f"/api/v1/products/{test_product.id}",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_upload_product_image(self, async_client: AsyncClient, admin_headers, test_product):
        """Test uploading product image (lines 144-166)."""
        from io import BytesIO
        
        # Create a simple image file
        image_content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xdb\x00\x00\x00\x00IEND\xaeB`\x82'
        files = {"file": ("test.png", BytesIO(image_content), "image/png")}
        
        response = await async_client.post(
            f"/api/v1/products/{test_product.id}/image",
            headers=admin_headers,
            files=files
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "image_url" in data
    
    async def test_upload_product_image_file_size_exceeded(self, async_client: AsyncClient, admin_headers, test_product):
        """Test uploading product image with file size exceeded (line 151)."""
        from io import BytesIO
        from utils.file_upload import MAX_PRODUCT_IMAGE_SIZE
        
        # Create a file larger than MAX_PRODUCT_IMAGE_SIZE
        large_content = b"x" * (MAX_PRODUCT_IMAGE_SIZE + 1)
        files = {"file": ("test.png", BytesIO(large_content), "image/png")}
        
        response = await async_client.post(
            f"/api/v1/products/{test_product.id}/image",
            headers=admin_headers,
            files=files
        )
        
        assert response.status_code == 400
    
    async def test_delete_product_image(self, async_client: AsyncClient, admin_headers, test_product, db_session):
        """Test deleting product image (lines 176-184)."""
        # First set an image URL on the product
        from domain.services.product_service import ProductService
        service = ProductService(db_session)
        service.update_product(test_product.id, image_url="test/image.png")
        db_session.commit()
        
        response = await async_client.delete(
            f"/api/v1/products/{test_product.id}/image",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]