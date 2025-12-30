"""
API tests for reporting endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from datetime import datetime, date

from domain.models.store import Store
from domain.models.order import Order


def test_get_orders_summary(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test getting orders summary report."""
    response = client.get(
        "/api/v1/reports/orders/summary",
        params={"store_id": test_store.id},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_orders" in data
    assert "total_revenue" in data
    assert "status_breakdown" in data


def test_get_daily_orders_report(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test getting daily orders report."""
    today = date.today()
    response = client.get(
        "/api/v1/reports/orders/daily",
        params={"store_id": test_store.id, "date": today.isoformat()},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_orders" in data
    assert "total_revenue" in data
    assert "hourly_breakdown" in data


def test_get_sales_report(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test getting sales report."""
    response = client.get(
        "/api/v1/reports/sales",
        params={"store_id": test_store.id},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_revenue" in data
    assert "total_tax" in data
    assert "payment_methods" in data


def test_export_report_csv(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test exporting report as CSV."""
    response = client.post(
        "/api/v1/reports/export",
        json={
            "report_type": "orders_summary",
            "format": "csv",
            "store_id": test_store.id
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/csv; charset=utf-8"


def test_export_report_json(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test exporting report as JSON."""
    response = client.post(
        "/api/v1/reports/export",
        json={
            "report_type": "orders_summary",
            "format": "json",
            "store_id": test_store.id
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"


def test_get_orders_summary_with_filters(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test getting orders summary with date filters."""
    from datetime import datetime, timedelta
    start_date = (datetime.now() - timedelta(days=7)).isoformat()
    end_date = datetime.now().isoformat()
    
    response = client.get(
        "/api/v1/reports/orders/summary",
        params={
            "store_id": test_store.id,
            "start_date": start_date,
            "end_date": end_date,
            "status": "Paid"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_orders" in data
