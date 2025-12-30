"""
API tests for QR code endpoints.
"""
import pytest
from domain.models.dining_table import DiningTable
from domain.models.store import Store


def test_resolve_qr_code_success(client, test_store, db_session):
    """Test successful QR code resolution."""
    from domain.models.dining_table import DiningTable, TableQRCode
    
    table = DiningTable(
        store_id=test_store.id,
        name_or_number="Table 1",
        area="Main",
        capacity=4,
        is_active=True
    )
    db_session.add(table)
    db_session.commit()
    db_session.refresh(table)
    
    # Create QR code
    qr_code_obj = TableQRCode(
        store_id=test_store.id,
        table_id=table.id,
        code="TEST-QR-CODE-123",
        is_active=True
    )
    db_session.add(qr_code_obj)
    db_session.commit()
    
    response = client.get(f"/api/v1/qr/TEST-QR-CODE-123")
    assert response.status_code == 200
    data = response.json()
    assert data["store_id"] == test_store.id
    assert data["table_id"] == table.id


def test_resolve_qr_code_not_found(client):
    """Test QR code resolution with invalid code."""
    response = client.get("/api/v1/qr/invalid-code")
    assert response.status_code == 404


def test_validate_table_success(client, test_store):
    """Test successful table validation."""
    from domain.models.dining_table import DiningTable
    from api.dependencies import get_db
    db = next(get_db())
    
    table = DiningTable(
        store_id=test_store.id,
        name_or_number="Table 1",
        area="Main",
        capacity=4,
        is_active=True
    )
    db.add(table)
    db.commit()
    db.refresh(table)
    
    response = client.post(
        "/api/v1/qr/validate-table",
        json={"store_id": test_store.id, "table_number": "Table 1"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["store_id"] == test_store.id
    assert data["table_id"] == table.id


def test_validate_table_not_found(client, test_store):
    """Test table validation with non-existent table."""
    response = client.post(
        "/api/v1/qr/validate-table",
        json={"store_id": test_store.id, "table_number": "NonExistent"}
    )
    assert response.status_code == 404


def test_validate_email_success(client):
    """Test successful email validation."""
    response = client.post(
        "/api/v1/qr/validate-email",
        json={"email": "test@example.com"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["valid"] is True


def test_validate_email_invalid(client):
    """Test email validation with invalid email."""
    response = client.post(
        "/api/v1/qr/validate-email",
        json={"email": "invalid-email"}
    )
    assert response.status_code == 422  # Validation error


def test_walk_in_success(client, test_store):
    """Test successful walk-in request."""
    response = client.post(
        "/api/v1/qr/walk-in",
        json={"store_id": test_store.id}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["store_id"] == test_store.id
    assert data["order_type"] == "walk-in"


def test_walk_in_store_not_found(client):
    """Test walk-in request with non-existent store."""
    response = client.post(
        "/api/v1/qr/walk-in",
        json={"store_id": 99999}
    )
    assert response.status_code == 404

