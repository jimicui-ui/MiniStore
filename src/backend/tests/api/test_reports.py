"""
API tests for reporting endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store


@pytest.mark.api
class TestReportEndpoints:
    """Test reporting API endpoints."""
    
    async def test_get_orders_summary(self, async_client: AsyncClient, admin_headers, test_store):
        """Test getting orders summary report."""
        response = await async_client.get(
            f"/api/v1/reports/orders/summary?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or isinstance(data, dict)
    
    async def test_get_daily_orders_report(self, async_client: AsyncClient, admin_headers, test_store):
        """Test getting daily orders report."""
        from datetime import date
        
        response = await async_client.get(
            f"/api/v1/reports/orders/daily?store_id={test_store.id}&date={date.today().isoformat()}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or isinstance(data, dict)
    
    async def test_get_sales_report(self, async_client: AsyncClient, admin_headers, test_store):
        """Test getting sales report."""
        response = await async_client.get(
            f"/api/v1/reports/sales?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or isinstance(data, dict)
    
    async def test_export_report_csv(self, async_client: AsyncClient, admin_headers, test_store):
        """Test exporting report as CSV (lines 101-108)."""
        response = await async_client.post(
            "/api/v1/reports/export",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "report_type": "orders_summary",
                "format": "csv"
            }
        )
        
        assert response.status_code in [200, 201]
        assert "text/csv" in response.headers.get("content-type", "")
    
    async def test_export_report_json(self, async_client: AsyncClient, admin_headers, test_store):
        """Test exporting report as JSON (lines 101-108)."""
        response = await async_client.post(
            "/api/v1/reports/export",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "report_type": "orders_summary",
                "format": "json"
            }
        )
        
        assert response.status_code in [200, 201]
        assert "application/json" in response.headers.get("content-type", "")
    
    async def test_export_report_exception_handling(self, async_client: AsyncClient, admin_headers, test_store):
        """Test export report exception handling (lines 107-108)."""
        from unittest.mock import patch
        
        # Mock the service to raise an exception
        with patch('api.routes.reports.ReportingService') as mock_service_class:
            mock_service = mock_service_class.return_value
            mock_service.export_report.side_effect = Exception("Test error")
            
            response = await async_client.post(
                "/api/v1/reports/export",
                headers=admin_headers,
                json={
                    "store_id": test_store.id,
                    "report_type": "orders_summary",
                    "format": "csv"
                }
            )
            
            assert response.status_code == 500
            assert "Failed to export report" in response.json().get("detail", "")