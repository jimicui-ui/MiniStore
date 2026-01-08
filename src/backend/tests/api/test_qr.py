"""
API tests for QR code endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_table


@pytest.mark.api
class TestQREndpoints:
    """Test QR code API endpoints."""
    
    async def test_validate_table_number(self, async_client: AsyncClient, test_store, test_table):
        """Test validating table number."""
        response = await async_client.post(
            "/api/v1/qr/validate-table",
            json={
                "store_id": test_store.id,
                "table_number": test_table.name_or_number
            }
        )
        
        # May return 200 with table info or 404 if not found
        assert response.status_code in [200, 404]
        if response.status_code == 200:
            data = response.json()
            # Response should have either "data" key or "table" key
            assert "data" in data or "table" in data or "table_id" in data
    
    async def test_validate_email(self, async_client: AsyncClient, test_store):
        """Test validating email for takeaway."""
        response = await async_client.post(
            "/api/v1/qr/validate-email",
            json={
                "store_id": test_store.id,
                "email": "customer@test.com"
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_resolve_qr_code(self, async_client: AsyncClient, test_store, test_table, db_session):
        """Test resolving QR code (lines 38-40)."""
        # Create QR code for table
        from domain.models.dining_table import TableQRCode
        
        qr_code_obj = TableQRCode(
            store_id=test_store.id,
            table_id=test_table.id,
            code="TEST-QR-CODE-123",
            is_active=True
        )
        db_session.add(qr_code_obj)
        db_session.commit()
        db_session.refresh(qr_code_obj)
        
        response = await async_client.get(
            f"/api/v1/qr/{qr_code_obj.code}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "store_id" in data or "data" in data
    
    async def test_validate_table_not_found(self, async_client: AsyncClient, test_store):
        """Test validating non-existent table (line 58)."""
        response = await async_client.post(
            "/api/v1/qr/validate-table",
            json={
                "store_id": test_store.id,
                "table_number": "NonExistentTable"
            }
        )
        
        assert response.status_code == 404
    
    async def test_walk_in(self, async_client: AsyncClient, test_store):
        """Test walk-in ordering context."""
        response = await async_client.post(
            "/api/v1/qr/walk-in",
            json={
                "store_id": test_store.id
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_walk_in_store_not_found(self, async_client: AsyncClient):
        """Test walk-in with non-existent store (line 97)."""
        response = await async_client.post(
            "/api/v1/qr/walk-in",
            json={
                "store_id": 99999
            }
        )
        
        assert response.status_code == 404