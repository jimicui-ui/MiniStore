"""
API tests for UI label endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store


@pytest.mark.api
class TestUILabelEndpoints:
    """Test UI label API endpoints."""
    
    async def test_list_ui_labels(self, async_client: AsyncClient, admin_headers, test_store):
        """Test listing UI labels."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/ui-labels",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_list_ui_labels_with_language(self, async_client: AsyncClient, admin_headers, test_store):
        """Test listing UI labels with language parameter."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/ui-labels?language=fr",
            headers=admin_headers
        )
        
        assert response.status_code == 200
    
    async def test_get_ui_label(self, async_client: AsyncClient, admin_headers, test_store, db_session):
        """Test getting specific UI label."""
        from domain.models.ui_label import UILabelTranslation
        
        label = UILabelTranslation(
            store_id=test_store.id,
            label_key="button.add_to_cart",
            language_code="en",
            label_value="Add to Cart"
        )
        db_session.add(label)
        db_session.commit()
        
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/ui-labels/button.add_to_cart?language=en",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "label_key" in data or "data" in data
    
    async def test_create_ui_label(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating UI label."""
        response = await async_client.post(
            f"/api/v1/stores/{test_store.id}/ui-labels",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "label_key": "button.test",
                "language_code": "en",
                "label_value": "Test Button"
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_delete_ui_label(self, async_client: AsyncClient, admin_headers, test_store, db_session):
        """Test deleting UI label."""
        from domain.models.ui_label import UILabelTranslation
        
        label = UILabelTranslation(
            store_id=test_store.id,
            label_key="button.to_delete",
            language_code="en",
            label_value="To Delete"
        )
        db_session.add(label)
        db_session.commit()
        
        response = await async_client.delete(
            f"/api/v1/stores/{test_store.id}/ui-labels/button.to_delete/en",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_get_ui_label_not_found(self, async_client: AsyncClient, admin_headers, test_store):
        """Test getting non-existent UI label (line 42)."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/ui-labels/nonexistent.label?language=en",
            headers=admin_headers
        )
        
        assert response.status_code == 404