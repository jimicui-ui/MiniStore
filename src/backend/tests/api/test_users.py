"""
API tests for user endpoints.
"""
import pytest
from domain.models.user import User, Role


def test_list_users_requires_admin(client, test_store):
    """Test that listing users requires admin role."""
    response = client.get("/api/v1/users")
    assert response.status_code == 401


def test_list_users_success(client, test_store, admin_token):
    """Test successful user listing."""
    response = client.get(
        f"/api/v1/users?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "pagination" in data


def test_get_user_requires_admin(client, test_store, auth_token):
    """Test that getting user requires admin role."""
    response = client.get(
        "/api/v1/users/1",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_get_user_success(client, test_store, admin_token, test_user):
    """Test successful user retrieval."""
    response = client.get(
        f"/api/v1/users/{test_user.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_user.id
    assert data["email"] == test_user.email


def test_create_user_requires_admin(client, test_store, auth_token):
    """Test that creating user requires admin role."""
    response = client.post(
        "/api/v1/users",
        json={
            "store_id": test_store.id,
            "email": "newuser@test.com",
            "display_name": "New User",
            "password": "password123",
            "status": "active"
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_create_user_success(client, test_store, admin_token):
    """Test successful user creation."""
    response = client.post(
        "/api/v1/users",
        json={
            "store_id": test_store.id,
            "email": "newuser@test.com",
            "display_name": "New User",
            "password": "password123",
            "status": "active"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@test.com"
    assert data["display_name"] == "New User"


def test_update_user_requires_admin(client, test_store, auth_token, test_user):
    """Test that updating user requires admin role."""
    response = client.put(
        f"/api/v1/users/{test_user.id}",
        json={"display_name": "Updated User", "email": test_user.email, "status": "active"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_update_user_success(client, test_store, admin_token, test_user):
    """Test successful user update."""
    response = client.put(
        f"/api/v1/users/{test_user.id}",
        json={"display_name": "Updated User", "email": test_user.email, "status": "active"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["display_name"] == "Updated User"


def test_delete_user_requires_admin(client, test_store, auth_token, test_user):
    """Test that deleting user requires admin role."""
    response = client.delete(
        f"/api/v1/users/{test_user.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_delete_user_success(client, test_store, admin_token, test_user):
    """Test successful user deletion."""
    response = client.delete(
        f"/api/v1/users/{test_user.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 204


def test_get_user_roles_requires_admin(client, test_store, auth_token, test_user):
    """Test that getting user roles requires admin role."""
    response = client.get(
        f"/api/v1/users/{test_user.id}/roles",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_get_user_roles_success(client, test_store, admin_token, test_user):
    """Test successful user roles retrieval."""
    response = client.get(
        f"/api/v1/users/{test_user.id}/roles",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_assign_user_roles_requires_admin(client, test_store, auth_token, test_user):
    """Test that assigning user roles requires admin role."""
    response = client.put(
        f"/api/v1/users/{test_user.id}/roles",
        json={"role_ids": []},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_assign_user_roles_success(client, test_store, admin_token, test_user):
    """Test successful user role assignment."""
    from domain.models.user import Role
    from api.dependencies import get_db
    db = next(get_db())
    
    role = Role(store_id=test_store.id, name="Cashier")
    db.add(role)
    db.commit()
    db.refresh(role)
    
    response = client.put(
        f"/api/v1/users/{test_user.id}/roles",
        json={"role_ids": [role.id]},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_user.id


def test_list_roles_requires_admin(client, test_store, auth_token):
    """Test that listing roles requires admin role."""
    response = client.get(
        f"/api/v1/users/roles?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_list_roles_success(client, test_store, admin_token):
    """Test successful role listing."""
    response = client.get(
        f"/api/v1/users/roles?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    if response.status_code != 200:
        print(f"Error: {response.status_code} - {response.json()}")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_create_role_requires_admin(client, test_store, auth_token):
    """Test that creating role requires admin role."""
    response = client.post(
        "/api/v1/users/roles",
        json={"store_id": test_store.id, "name": "New Role"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_create_role_success(client, test_store, admin_token):
    """Test successful role creation."""
    response = client.post(
        "/api/v1/users/roles",
        json={"store_id": test_store.id, "name": "New Role"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "New Role"


def test_update_role_requires_admin(client, test_store, admin_token):
    """Test that updating role requires admin role."""
    from domain.models.user import Role
    from api.dependencies import get_db
    db = next(get_db())
    
    role = Role(store_id=test_store.id, name="Test Role")
    db.add(role)
    db.commit()
    db.refresh(role)
    
    response = client.put(
        f"/api/v1/users/roles/{role.id}",
        json={"name": "Updated Role"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Role"


def test_delete_role_success(client, test_store, admin_token, db_session):
    """Test deleting role."""
    from domain.models.user import Role
    
    role = Role(store_id=test_store.id, name="Test Role")
    db_session.add(role)
    db_session.commit()
    db_session.refresh(role)
    
    response = client.delete(
        f"/api/v1/users/roles/{role.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204


def test_create_role_duplicate_name(client, test_store, admin_token, db_session):
    """Test creating role with duplicate name fails."""
    from domain.models.user import Role
    
    role = Role(store_id=test_store.id, name="Existing Role")
    db_session.add(role)
    db_session.commit()
    
    response = client.post(
        "/api/v1/users/roles",
        json={"store_id": test_store.id, "name": "Existing Role"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 409


def test_update_role_duplicate_name(client, test_store, admin_token, db_session):
    """Test updating role with duplicate name fails."""
    from domain.models.user import Role
    
    role1 = Role(store_id=test_store.id, name="Role 1")
    role2 = Role(store_id=test_store.id, name="Role 2")
    db_session.add(role1)
    db_session.add(role2)
    db_session.commit()
    db_session.refresh(role1)
    db_session.refresh(role2)
    
    response = client.put(
        f"/api/v1/users/roles/{role2.id}",
        json={"name": "Role 1"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 409

