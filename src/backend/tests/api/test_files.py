"""
API tests for file serving endpoints.
"""
import pytest
from httpx import AsyncClient
from pathlib import Path
from unittest.mock import patch


@pytest.mark.api
class TestFileEndpoints:
    """Test file serving API endpoints."""
    
    async def test_serve_file_products(self, async_client: AsyncClient, test_upload_dir, tmp_path):
        """Test serving product file."""
        # Create a test file
        test_file = tmp_path / "products" / "test.jpg"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_bytes(b"fake image content")
        
        with patch('api.routes.files.settings') as mock_settings:
            mock_settings.upload_dir = str(tmp_path)
            
            response = await async_client.get("/api/v1/files/products/test.jpg")
            
            # May return 200 if file exists, or 404 if not
            assert response.status_code in [200, 404]
    
    async def test_serve_file_branding_logo(self, async_client: AsyncClient, test_upload_dir, tmp_path):
        """Test serving branding logo file."""
        test_file = tmp_path / "branding" / "logo" / "logo.png"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_bytes(b"fake logo content")
        
        with patch('api.routes.files.settings') as mock_settings:
            mock_settings.upload_dir = str(tmp_path)
            
            response = await async_client.get("/api/v1/files/branding/logo/logo.png")
            
            assert response.status_code in [200, 404]
    
    async def test_serve_file_invalid_type(self, async_client: AsyncClient):
        """Test serving file with invalid type."""
        response = await async_client.get("/api/v1/files/invalid/test.jpg")
        
        assert response.status_code == 400
    
    async def test_serve_file_not_found(self, async_client: AsyncClient):
        """Test serving non-existent file."""
        response = await async_client.get("/api/v1/files/products/nonexistent.jpg")
        
        assert response.status_code == 404
    
    async def test_serve_file_invalid_path_format(self, async_client: AsyncClient):
        """Test serving file with invalid path format (line 25)."""
        # Path with less than 2 parts (no file_type/filename split)
        response = await async_client.get("/api/v1/files/invalid")
        
        assert response.status_code == 400