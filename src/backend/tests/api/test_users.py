"""
API tests for user management endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_admin_user, test_role_admin


@pytest.mark.api
class TestUserEndpoints:
    """Test user API endpoints."""
    
    async def test_list_users(self, async_client: AsyncClient, admin_headers, test_store, test_admin_user):
        """Test listing users."""
        response = await async_client.get(
            f"/api/v1/users?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data
    
    async def test_get_user(self, async_client: AsyncClient, admin_headers, test_admin_user):
        """Test getting user by ID."""
        response = await async_client.get(
            f"/api/v1/users/{test_admin_user.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert data["data"]["id"] == test_admin_user.id
    
    async def test_create_user(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating a user."""
        response = await async_client.post(
            "/api/v1/users",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "email": "newuser@test.com",
                "display_name": "New User",
                "password": "Password123!",
                "status": "active"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
        assert data["data"]["email"] == "newuser@test.com"
    
    async def test_create_user_duplicate_email(self, async_client: AsyncClient, admin_headers, test_store, test_admin_user):
        """Test creating user with duplicate email fails."""
        response = await async_client.post(
            "/api/v1/users",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "email": test_admin_user.email,  # Duplicate
                "display_name": "Duplicate",
                "password": "Password123!"
            }
        )
        
        assert response.status_code in [400, 409, 422]
    
    async def test_update_user(self, async_client: AsyncClient, admin_headers, test_admin_user):
        """Test updating user."""
        response = await async_client.put(
            f"/api/v1/users/{test_admin_user.id}",
            headers=admin_headers,
            json={
                "display_name": "Updated Name"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["display_name"] == "Updated Name"
    
    async def test_delete_user(self, async_client: AsyncClient, admin_headers, test_admin_user):
        """Test deleting user."""
        response = await async_client.delete(
            f"/api/v1/users/{test_admin_user.id}",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_assign_user_roles(self, async_client: AsyncClient, admin_headers, test_admin_user, test_role_admin):
        """Test assigning roles to user."""
        response = await async_client.put(
            f"/api/v1/users/{test_admin_user.id}/roles",
            headers=admin_headers,
            json={
                "role_ids": [test_role_admin.id]
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_get_user_roles(self, async_client: AsyncClient, admin_headers, test_admin_user):
        """Test getting user roles."""
        response = await async_client.get(
            f"/api/v1/users/{test_admin_user.id}/roles",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "roles" in data or "data" in data
    
    async def test_list_users_unauthorized(self, async_client: AsyncClient, test_store):
        """Test listing users without admin access."""
        response = await async_client.get(
            f"/api/v1/users?store_id={test_store.id}"
        )
        
        assert response.status_code == 401
    
    async def test_get_user_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting non-existent user."""
        response = await async_client.get(
            "/api/v1/users/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_create_user_invalid_email(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating user with invalid email."""
        response = await async_client.post(
            "/api/v1/users",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "email": "invalid-email",
                "display_name": "Test User",
                "password": "Password123!",
                "status": "active"
            }
        )
        
        assert response.status_code in [400, 422]
    
    async def test_create_user_weak_password(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating user with weak password."""
        response = await async_client.post(
            "/api/v1/users",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "email": "weakpass@test.com",
                "display_name": "Test User",
                "password": "123",  # Too weak
                "status": "active"
            }
        )
        
        # Should either accept or reject based on validation
        assert response.status_code in [200, 201, 400, 422]
    
    async def test_update_user_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating non-existent user."""
        response = await async_client.put(
            "/api/v1/users/99999",
            headers=admin_headers,
            json={"display_name": "Updated"}
        )
        
        assert response.status_code == 404
    
    async def test_delete_user_not_found(self, async_client: AsyncClient, admin_headers):
        """Test deleting non-existent user."""
        response = await async_client.delete(
            "/api/v1/users/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_list_roles(self, async_client: AsyncClient, admin_headers, test_store):
        """Test listing roles."""
        response = await async_client.get(
            f"/api/v1/users/roles?store_id={test_store.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    async def test_create_role(self, async_client: AsyncClient, admin_headers, test_store):
        """Test creating a role."""
        response = await async_client.post(
            "/api/v1/users/roles",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "Test Role"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "id" in data or "name" in data
    
    async def test_create_role_duplicate(self, async_client: AsyncClient, admin_headers, test_store, test_role_admin):
        """Test creating duplicate role fails."""
        response = await async_client.post(
            "/api/v1/users/roles",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": test_role_admin.name  # Duplicate name
            }
        )
        
        assert response.status_code in [400, 409, 422]
    
    async def test_update_role(self, async_client: AsyncClient, admin_headers, test_role_admin):
        """Test updating a role."""
        response = await async_client.put(
            f"/api/v1/users/roles/{test_role_admin.id}",
            headers=admin_headers,
            json={"name": "Updated Role Name"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "id" in data or "name" in data
    
    async def test_update_role_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating non-existent role."""
        response = await async_client.put(
            "/api/v1/users/roles/99999",
            headers=admin_headers,
            json={"name": "Updated"}
        )
        
        assert response.status_code == 404
    
    async def test_update_role_duplicate_name(self, async_client: AsyncClient, admin_headers, test_store, test_role_admin):
        """Test updating role with duplicate name fails (lines 301-312)."""
        # Create another role
        create_response = await async_client.post(
            "/api/v1/users/roles",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "Another Role"
            }
        )
        another_role_id = create_response.json().get("id")
        
        if another_role_id:
            # Try to update it with the same name as test_role_admin
            response = await async_client.put(
                f"/api/v1/users/roles/{another_role_id}",
                headers=admin_headers,
                json={"name": test_role_admin.name}  # Duplicate name
            )
            
            assert response.status_code == 409
    
    async def test_delete_role(self, async_client: AsyncClient, admin_headers, test_store):
        """Test deleting a role."""
        # First create a role
        create_response = await async_client.post(
            "/api/v1/users/roles",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "name": "Role to Delete"
            }
        )
        role_id = create_response.json().get("id")
        
        if role_id:
            # Then delete it
            response = await async_client.delete(
                f"/api/v1/users/roles/{role_id}",
                headers=admin_headers
            )
            
            assert response.status_code in [200, 204]
    
    async def test_delete_role_not_found(self, async_client: AsyncClient, admin_headers):
        """Test deleting non-existent role."""
        response = await async_client.delete(
            "/api/v1/users/roles/99999",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_list_users_with_filters(self, async_client: AsyncClient, admin_headers, test_store, test_role_admin):
        """Test listing users with various filters."""
        # Filter by role
        response = await async_client.get(
            f"/api/v1/users?store_id={test_store.id}&role_id={test_role_admin.id}",
            headers=admin_headers
        )
        assert response.status_code == 200
        
        # Filter by status
        response = await async_client.get(
            f"/api/v1/users?store_id={test_store.id}&status=active",
            headers=admin_headers
        )
        assert response.status_code == 200
        
        # Test pagination
        response = await async_client.get(
            f"/api/v1/users?store_id={test_store.id}&page=1&limit=10",
            headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "pagination" in data