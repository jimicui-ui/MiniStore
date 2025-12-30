"""
API tests for authentication endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from domain.models.user import User
from utils.security import get_password_hash, verify_password


def test_login_success(client: TestClient, db_session: Session, test_store):
    """Test successful login."""
    from domain.models.user import User
    from utils.security import get_password_hash
    
    # Create user with known password
    user = User(
        store_id=test_store.id,
        email="test@example.com",
        display_name="Test User",
        password_hash=get_password_hash("test123"),
        status="active"
    )
    db_session.add(user)
    db_session.commit()
    
    response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "test123"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_login_invalid_credentials(client: TestClient, db_session: Session):
    """Test login with invalid credentials."""
    response = client.post("/api/v1/auth/login", json={
        "email": "invalid@example.com",
        "password": "wrongpassword"
    })
    
    assert response.status_code == 401


def test_get_me_requires_auth(client: TestClient):
    """Test that /me endpoint requires authentication."""
    response = client.get("/api/v1/auth/me")
    
    assert response.status_code == 401  # Unauthorized without token


def test_get_me_with_token(client: TestClient, auth_token: str, test_user):
    """Test getting current user info with valid token."""
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == test_user.email


def test_refresh_token(client: TestClient, db_session: Session, test_store):
    """Test refreshing access token."""
    from domain.models.user import User
    from utils.security import get_password_hash, create_refresh_token
    
    password = "test123"
    password_hash = get_password_hash(password)
    user = User(
        store_id=test_store.id,
        email="test@example.com",
        display_name="Test User",
        password_hash=password_hash,
        status="active"
    )
    db_session.add(user)
    db_session.commit()
    
    # Login first
    login_response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": password
    })
    assert login_response.status_code == 200
    refresh_token = login_response.json()["refresh_token"]
    
    # Refresh token
    response = client.post("/api/v1/auth/refresh", json={
        "refresh_token": refresh_token
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


def test_logout(client: TestClient, auth_token: str):
    """Test logout endpoint."""
    response = client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "message" in data


def test_get_user_roles(client: TestClient, auth_token: str, test_user):
    """Test getting current user roles."""
    response = client.get(
        "/api/v1/auth/roles",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "roles" in data
    assert isinstance(data["roles"], list)


def test_refresh_token_invalid(client: TestClient):
    """Test refreshing with invalid token."""
    response = client.post("/api/v1/auth/refresh", json={
        "refresh_token": "invalid_token"
    })
    
    assert response.status_code == 401

