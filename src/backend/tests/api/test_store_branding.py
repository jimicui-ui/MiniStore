"""
API tests for store branding endpoints.
"""
import pytest
from httpx import AsyncClient
from io import BytesIO
from tests.fixtures.database import test_store


@pytest.mark.api
class TestStoreBrandingEndpoints:
    """Test store branding API endpoints."""
    
    async def test_upload_store_icon(self, async_client: AsyncClient, admin_headers, test_store, test_upload_dir):
        """Test uploading store icon."""
        # Create a fake image file
        fake_image = BytesIO(b"fake image content")
        files = {"file": ("icon.png", fake_image, "image/png")}
        
        response = await async_client.post(
            f"/api/v1/stores/{test_store.id}/branding/icon",
            headers=admin_headers,
            files=files
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "icon_url" in data
    
    async def test_upload_store_logo(self, async_client: AsyncClient, admin_headers, test_store):
        """Test uploading store logo."""
        fake_image = BytesIO(b"fake logo content")
        files = {"file": ("logo.png", fake_image, "image/png")}
        
        response = await async_client.post(
            f"/api/v1/stores/{test_store.id}/branding/logo",
            headers=admin_headers,
            files=files
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "logo_url" in data
    
    async def test_upload_store_background(self, async_client: AsyncClient, admin_headers, test_store):
        """Test uploading store background."""
        fake_image = BytesIO(b"fake background content")
        files = {"file": ("background.jpg", fake_image, "image/jpeg")}
        
        response = await async_client.post(
            f"/api/v1/stores/{test_store.id}/branding/background",
            headers=admin_headers,
            files=files
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "background_image_url" in data
    
    async def test_upload_invalid_file_type(self, async_client: AsyncClient, admin_headers, test_store):
        """Test uploading invalid file type."""
        fake_file = BytesIO(b"fake pdf content")
        files = {"file": ("document.pdf", fake_file, "application/pdf")}
        
        response = await async_client.post(
            f"/api/v1/stores/{test_store.id}/branding/icon",
            headers=admin_headers,
            files=files
        )
        
        assert response.status_code == 400
    
    async def test_update_theme(self, async_client: AsyncClient, admin_headers, test_store):
        """Test updating theme settings."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}/branding/theme",
            headers=admin_headers,
            json={
                "theme_primary_color": "#FF5733",
                "theme_secondary_color": "#33FF57",
                "theme_text_color": "#000000",
                "theme_font_family": "Arial",
                "theme_font_size": "medium"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or "theme_primary_color" in str(data)
    
    async def test_upload_store_icon_file_size_exceeded(self, async_client: AsyncClient, admin_headers, test_store):
        """Test uploading store icon with file size exceeded (line 30)."""
        from utils.file_upload import MAX_BRANDING_SIZE
        # Create a file larger than MAX_BRANDING_SIZE
        large_content = b"x" * (MAX_BRANDING_SIZE + 1)
        files = {"file": ("icon.png", BytesIO(large_content), "image/png")}
        
        response = await async_client.post(
            f"/api/v1/stores/{test_store.id}/branding/icon",
            headers=admin_headers,
            files=files
        )
        
        assert response.status_code == 400
    
    async def test_upload_store_logo_file_size_exceeded(self, async_client: AsyncClient, admin_headers, test_store):
        """Test uploading store logo with file size exceeded (line 58)."""
        from utils.file_upload import MAX_BRANDING_SIZE
        large_content = b"x" * (MAX_BRANDING_SIZE + 1)
        files = {"file": ("logo.png", BytesIO(large_content), "image/png")}
        
        response = await async_client.post(
            f"/api/v1/stores/{test_store.id}/branding/logo",
            headers=admin_headers,
            files=files
        )
        
        assert response.status_code == 400
    
    async def test_upload_store_background_file_size_exceeded(self, async_client: AsyncClient, admin_headers, test_store):
        """Test uploading store background with file size exceeded (line 86)."""
        from utils.file_upload import MAX_BRANDING_SIZE
        large_content = b"x" * (MAX_BRANDING_SIZE + 1)
        files = {"file": ("background.jpg", BytesIO(large_content), "image/jpeg")}
        
        response = await async_client.post(
            f"/api/v1/stores/{test_store.id}/branding/background",
            headers=admin_headers,
            files=files
        )
        
        assert response.status_code == 400
    
    async def test_delete_store_icon(self, async_client: AsyncClient, admin_headers, test_store, db_session):
        """Test deleting store icon (lines 113, 127-135, 145-153)."""
        # First set an icon URL
        from domain.services.store_service import StoreService
        service = StoreService(db_session)
        store = service.get_store(test_store.id)
        store.icon_url = "test/icon.png"
        db_session.commit()
        
        response = await async_client.delete(
            f"/api/v1/stores/{test_store.id}/branding/icon",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_delete_store_logo(self, async_client: AsyncClient, admin_headers, test_store, db_session):
        """Test deleting store logo (lines 127-135)."""
        # First set a logo URL
        from domain.services.store_service import StoreService
        service = StoreService(db_session)
        store = service.get_store(test_store.id)
        store.logo_url = "test/logo.png"
        db_session.commit()
        
        response = await async_client.delete(
            f"/api/v1/stores/{test_store.id}/branding/logo",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_delete_store_background(self, async_client: AsyncClient, admin_headers, test_store, db_session):
        """Test deleting store background (lines 145-153)."""
        # First set a background URL
        from domain.services.store_service import StoreService
        service = StoreService(db_session)
        store = service.get_store(test_store.id)
        store.background_image_url = "test/background.jpg"
        db_session.commit()
        
        response = await async_client.delete(
            f"/api/v1/stores/{test_store.id}/branding/background",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]