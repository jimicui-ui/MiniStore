"""
Unit tests for security utilities.
"""
import pytest
from datetime import datetime, timedelta
from utils.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token
)
from config import settings


def test_get_password_hash():
    """Test password hashing."""
    password = "test_password_123"
    hashed = get_password_hash(password)
    
    assert isinstance(hashed, str)
    assert hashed != password
    assert len(hashed) > 0


def test_get_password_hash_long_password():
    """Test password hashing with long password (over 72 bytes)."""
    # Create a password longer than 72 bytes
    long_password = "a" * 100
    hashed = get_password_hash(long_password)
    
    assert isinstance(hashed, str)
    assert hashed != long_password


def test_verify_password_success():
    """Test successful password verification."""
    password = "test_password_123"
    hashed = get_password_hash(password)
    
    assert verify_password(password, hashed) is True


def test_verify_password_failure():
    """Test failed password verification."""
    password = "test_password_123"
    wrong_password = "wrong_password"
    hashed = get_password_hash(password)
    
    assert verify_password(wrong_password, hashed) is False


def test_verify_password_long_password():
    """Test password verification with long password."""
    long_password = "a" * 100
    hashed = get_password_hash(long_password)
    
    assert verify_password(long_password, hashed) is True
    assert verify_password("wrong", hashed) is False


def test_create_access_token():
    """Test creating access token."""
    data = {"user_id": 1, "store_id": 1}
    token = create_access_token(data)
    
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_access_token_with_expires_delta():
    """Test creating access token with custom expiration."""
    data = {"user_id": 1, "store_id": 1}
    expires_delta = timedelta(minutes=60)
    token = create_access_token(data, expires_delta=expires_delta)
    
    assert isinstance(token, str)
    
    # Decode and verify expiration
    payload = decode_token(token)
    assert payload is not None
    assert "exp" in payload
    assert "user_id" in payload


def test_create_refresh_token():
    """Test creating refresh token."""
    data = {"user_id": 1, "store_id": 1}
    token = create_refresh_token(data)
    
    assert isinstance(token, str)
    assert len(token) > 0
    
    # Decode and verify
    payload = decode_token(token)
    assert payload is not None
    assert "exp" in payload
    assert payload.get("type") == "refresh"


def test_decode_token_success():
    """Test successful token decoding."""
    data = {"user_id": 1, "store_id": 1}
    token = create_access_token(data)
    
    payload = decode_token(token)
    assert payload is not None
    assert payload["user_id"] == 1
    assert payload["store_id"] == 1
    assert payload.get("type") == "access"


def test_decode_token_invalid():
    """Test decoding invalid token."""
    invalid_token = "invalid.token.here"
    payload = decode_token(invalid_token)
    
    assert payload is None


def test_decode_token_expired():
    """Test decoding expired token."""
    data = {"user_id": 1, "store_id": 1}
    # Create token with past expiration
    expires_delta = timedelta(minutes=-60)
    token = create_access_token(data, expires_delta=expires_delta)
    
    payload = decode_token(token)
    # Should return None for expired token
    assert payload is None

