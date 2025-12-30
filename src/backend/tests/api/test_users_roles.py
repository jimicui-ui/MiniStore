"""
API tests for user and role management endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from domain.models.store import Store
from domain.models.user import Role


def test_update_role(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test updating a role."""
    role = Role(store_id=test_store.id, name="Cashier")
    db_session.add(role)
    db_session.commit()
    
    response = client.put(
        f"/api/v1/users/roles/{role.id}",
        json={"name": "Senior Cashier"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Senior Cashier"

