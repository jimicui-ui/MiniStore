"""
User and authentication fixtures for testing.
"""
import pytest
import pytest_asyncio
from typing import Dict
from httpx import AsyncClient
from tests.fixtures.database import test_admin_user, test_cashier_user


@pytest_asyncio.fixture
async def admin_token(async_client: AsyncClient, test_admin_user) -> str:
    """Get authentication token for admin user."""
    response = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": test_admin_user.email,
            "password": "TestPassword123!"  # Default password from factory
        }
    )
    assert response.status_code == 200
    data = response.json()
    return data["access_token"]


@pytest_asyncio.fixture
async def cashier_token(async_client: AsyncClient, test_cashier_user) -> str:
    """Get authentication token for cashier user."""
    response = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": test_cashier_user.email,
            "password": "TestPassword123!"  # Default password from factory
        }
    )
    assert response.status_code == 200
    data = response.json()
    return data["access_token"]


@pytest_asyncio.fixture
async def admin_headers(admin_token: str) -> Dict[str, str]:
    """Get authorization headers for admin user."""
    return {"Authorization": f"Bearer {admin_token}"}


@pytest_asyncio.fixture
async def cashier_headers(cashier_token: str) -> Dict[str, str]:
    """Get authorization headers for cashier user."""
    return {"Authorization": f"Bearer {cashier_token}"}
