"""
API tests for table endpoints.
"""
import pytest
from domain.models.dining_table import DiningTable


def test_list_tables_requires_auth(client, test_store):
    """Test that listing tables requires authentication."""
    response = client.get(f"/api/v1/tables/stores/{test_store.id}/tables")
    assert response.status_code == 401


def test_list_tables_success(client, test_store, auth_token):
    """Test successful table listing."""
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
    
    response = client.get(
        f"/api/v1/tables/stores/{test_store.id}/tables",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


def test_get_table_requires_auth(client):
    """Test that getting table requires authentication."""
    response = client.get("/api/v1/tables/1")
    assert response.status_code == 401


def test_get_table_success(client, test_store, auth_token):
    """Test successful table retrieval."""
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
    
    response = client.get(
        f"/api/v1/tables/{table.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == table.id
    assert data["name_or_number"] == "Table 1"


def test_create_table_requires_admin(client, test_store, auth_token):
    """Test that creating table requires admin role."""
    response = client.post(
        f"/api/v1/tables/stores/{test_store.id}/tables",
        json={
            "name_or_number": "Table 2",
            "area": "Main",
            "capacity": 4,
            "is_active": True
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_create_table_success(client, test_store, admin_token):
    """Test successful table creation."""
    response = client.post(
        f"/api/v1/tables/stores/{test_store.id}/tables",
        json={
            "store_id": test_store.id,
            "name_or_number": "Table 2",
            "area": "Main",
            "capacity": 4,
            "is_active": True
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name_or_number"] == "Table 2"
    assert data["capacity"] == 4


def test_update_table_requires_admin(client, test_store, auth_token):
    """Test that updating table requires admin role."""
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
    
    response = client.put(
        f"/api/v1/tables/{table.id}",
        json={"name_or_number": "Updated Table", "area": "Main", "capacity": 6, "is_active": True},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_update_table_success(client, test_store, admin_token):
    """Test successful table update."""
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
    
    response = client.put(
        f"/api/v1/tables/{table.id}",
        json={"name_or_number": "Updated Table", "area": "Main", "capacity": 6, "is_active": True},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name_or_number"] == "Updated Table"
    assert data["capacity"] == 6


def test_delete_table_requires_admin(client, test_store, auth_token):
    """Test that deleting table requires admin role."""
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
    
    response = client.delete(
        f"/api/v1/tables/{table.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_delete_table_success(client, test_store, admin_token):
    """Test successful table deletion."""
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
    
    response = client.delete(
        f"/api/v1/tables/{table.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 204

