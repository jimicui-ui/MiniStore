"""
Custom assertion helpers for testing.
"""
from typing import Any, Dict, Optional


def assert_success_response(response: Any, expected_status: int = 200):
    """Assert that response is a successful API response."""
    assert response.status_code == expected_status
    assert "data" in response.json() or "message" in response.json()


def assert_error_response(
    response: Any,
    expected_status: int,
    expected_code: Optional[str] = None
):
    """Assert that response is an error API response."""
    assert response.status_code == expected_status
    data = response.json()
    assert "error" in data
    assert "code" in data["error"]
    assert "message" in data["error"]
    
    if expected_code:
        assert data["error"]["code"] == expected_code


def assert_paginated_response(response: Any):
    """Assert that response is a paginated list response."""
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "pagination" in data
    assert "page" in data["pagination"]
    assert "limit" in data["pagination"]
    assert "total" in data["pagination"]


def assert_order_number_format(order_number: str):
    """Assert that order number follows the correct format."""
    assert order_number.startswith("ORD-")
    parts = order_number.split("-")
    assert len(parts) == 7  # ORD-yyyy-MM-dd-HH-mm-ss-XX
    assert len(parts[1]) == 4  # Year
    assert len(parts[2]) == 2  # Month
    assert len(parts[3]) == 2  # Day
    assert len(parts[4]) == 2  # Hour
    assert len(parts[5]) == 2  # Minute
    assert len(parts[6]) == 2  # Second
    assert len(parts[7]) == 2  # Random number
