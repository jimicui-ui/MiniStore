"""
Test HTTP client utilities.
"""
from typing import Optional, Dict
from httpx import AsyncClient


async def get_authenticated_client(
    async_client: AsyncClient,
    token: str
) -> AsyncClient:
    """
    Get an authenticated async client with token.
    Note: This is a helper function. In practice, you'll set headers on each request.
    """
    # httpx AsyncClient doesn't support default headers directly,
    # so you'll need to pass headers in each request
    return async_client


def get_auth_headers(token: str) -> Dict[str, str]:
    """Get authorization headers dictionary."""
    return {"Authorization": f"Bearer {token}"}
