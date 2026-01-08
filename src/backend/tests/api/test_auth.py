"""
API tests for authentication endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_admin_user, test_cashier_user


@pytest.mark.api
class TestAuthEndpoints:
    """Test authentication API endpoints."""
    
    async def test_login_success(self, async_client: AsyncClient, test_admin_user):
        """Test successful login."""
        response = await async_client.post(
            "/api/v1/auth/login",
            json={
                "email": test_admin_user.email,
                "password": "TestPassword123!"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
        assert data["user"]["email"] == test_admin_user.email
    
    async def test_login_invalid_email(self, async_client: AsyncClient):
        """Test login with invalid email."""
        response = await async_client.post(
            "/api/v1/auth/login",
            json={
                "email": "nonexistent@test.com",
                "password": "password"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "UNAUTHORIZED"
    
    async def test_login_invalid_password(self, async_client: AsyncClient, test_admin_user):
        """Test login with invalid password."""
        response = await async_client.post(
            "/api/v1/auth/login",
            json={
                "email": test_admin_user.email,
                "password": "WrongPassword"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "UNAUTHORIZED"
    
    async def test_login_missing_fields(self, async_client: AsyncClient):
        """Test login with missing fields."""
        response = await async_client.post(
            "/api/v1/auth/login",
            json={
                "email": "test@test.com"
                # Missing password
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    async def test_login_empty_email_password(self, async_client: AsyncClient):
        """Test login with empty email/password."""
        # Empty email
        response = await async_client.post(
            "/api/v1/auth/login",
            json={
                "email": "",
                "password": "password"
            }
        )
        assert response.status_code in [400, 422]  # Validation error
        
        # Empty password
        response = await async_client.post(
            "/api/v1/auth/login",
            json={
                "email": "test@test.com",
                "password": ""
            }
        )
        assert response.status_code in [400, 422]  # Validation error
    
    async def test_login_disabled_user(self, async_client: AsyncClient, db_session, test_store):
        """Test login with disabled user."""
        from domain.models.user import User
        from utils.security import get_password_hash
        
        disabled_user = User(
            store_id=test_store.id,
            email="disabled@test.com",
            display_name="Disabled User",
            password_hash=get_password_hash("TestPassword123!"),
            status="inactive"
        )
        db_session.add(disabled_user)
        db_session.commit()
        
        response = await async_client.post(
            "/api/v1/auth/login",
            json={
                "email": "disabled@test.com",
                "password": "TestPassword123!"
            }
        )
        
        assert response.status_code in [400, 401]  # Should reject disabled user
    
    async def test_refresh_token_success(self, async_client: AsyncClient, test_admin_user):
        """Test successful token refresh."""
        # First login to get refresh token
        login_response = await async_client.post(
            "/api/v1/auth/login",
            json={
                "email": test_admin_user.email,
                "password": "TestPassword123!"
            }
        )
        login_data = login_response.json()
        refresh_token = login_data["refresh_token"]
        
        # Refresh access token
        response = await async_client.post(
            "/api/v1/auth/refresh",
            json={
                "refresh_token": refresh_token
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    async def test_refresh_token_invalid(self, async_client: AsyncClient):
        """Test refresh with invalid token."""
        response = await async_client.post(
            "/api/v1/auth/refresh",
            json={
                "refresh_token": "invalid.token.here"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "error" in data
    
    async def test_refresh_token_missing(self, async_client: AsyncClient):
        """Test refresh with missing token."""
        response = await async_client.post(
            "/api/v1/auth/refresh",
            json={}
        )
        
        assert response.status_code in [400, 401, 422]  # Validation or unauthorized error
    
    async def test_get_current_user_invalid_token(self, async_client: AsyncClient):
        """Test getting current user with invalid token."""
        response = await async_client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid.token.here"}
        )
        
        # Should return 401 for invalid token
        assert response.status_code == 401
        # May or may not have error field depending on implementation
        if response.status_code == 401:
            try:
                data = response.json()
                # If response has JSON, check for error field
                if isinstance(data, dict):
                    assert "error" in data or "detail" in data or "message" in data
            except Exception:
                # If no JSON, that's also acceptable for 401
                pass
    
    async def test_get_current_user(self, async_client: AsyncClient, admin_headers, test_admin_user):
        """Test getting current user info."""
        response = await async_client.get(
            "/api/v1/auth/me",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_admin_user.id
        assert data["email"] == test_admin_user.email
        assert "roles" in data
    
    async def test_get_current_user_unauthorized(self, async_client: AsyncClient):
        """Test getting current user without authentication."""
        response = await async_client.get("/api/v1/auth/me")
        
        assert response.status_code == 401
    
    async def test_get_user_roles(self, async_client: AsyncClient, admin_headers):
        """Test getting user roles."""
        response = await async_client.get(
            "/api/v1/auth/roles",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "roles" in data
        assert isinstance(data["roles"], list)
    
    async def test_logout(self, async_client: AsyncClient, admin_headers):
        """Test logout."""
        response = await async_client.post(
            "/api/v1/auth/logout",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
