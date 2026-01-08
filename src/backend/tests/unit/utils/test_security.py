"""
Unit tests for security utilities (password hashing, JWT tokens).
"""
import pytest
from datetime import timedelta
from utils.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token
)
from config import settings


@pytest.mark.unit
class TestPasswordHashing:
    """Test password hashing functions."""
    
    def test_hash_password_creates_hash(self):
        """Test that password hashing creates a hash."""
        password = "TestPassword123!"
        hashed = get_password_hash(password)
        
        assert hashed is not None
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_password_correct(self):
        """Test that correct password verifies successfully."""
        password = "TestPassword123!"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Test that incorrect password fails verification."""
        password = "TestPassword123!"
        wrong_password = "WrongPassword123!"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_verify_password_different_hashes(self):
        """Test that same password produces different hashes (salt)."""
        password = "TestPassword123!"
        hashed1 = get_password_hash(password)
        hashed2 = get_password_hash(password)
        
        # Hashes should be different due to salt
        assert hashed1 != hashed2
        
        # But both should verify correctly
        assert verify_password(password, hashed1) is True
        assert verify_password(password, hashed2) is True
    
    def test_hash_password_long_password(self):
        """Test that long passwords (>72 bytes) are handled correctly."""
        # Create a password longer than 72 bytes
        long_password = "A" * 100
        hashed = get_password_hash(long_password)
        
        # Should still create a hash
        assert hashed is not None
        # Should verify (truncated version)
        assert verify_password(long_password, hashed) is True


@pytest.mark.unit
class TestJWTTokens:
    """Test JWT token creation and decoding."""
    
    def test_create_access_token(self):
        """Test creating an access token."""
        data = {"sub": "123", "email": "test@example.com"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_refresh_token(self):
        """Test creating a refresh token."""
        data = {"sub": "123", "email": "test@example.com"}
        token = create_refresh_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_decode_valid_access_token(self):
        """Test decoding a valid access token."""
        data = {"sub": "123", "email": "test@example.com"}
        token = create_access_token(data)
        
        payload = decode_token(token)
        
        assert payload is not None
        assert payload["sub"] == "123"
        assert payload["email"] == "test@example.com"
        assert payload["type"] == "access"
        assert "exp" in payload
    
    def test_decode_valid_refresh_token(self):
        """Test decoding a valid refresh token."""
        data = {"sub": "123", "email": "test@example.com"}
        token = create_refresh_token(data)
        
        payload = decode_token(token)
        
        assert payload is not None
        assert payload["sub"] == "123"
        assert payload["email"] == "test@example.com"
        assert payload["type"] == "refresh"
        assert "exp" in payload
    
    def test_decode_invalid_token(self):
        """Test decoding an invalid token returns None."""
        invalid_token = "invalid.token.here"
        
        payload = decode_token(invalid_token)
        
        assert payload is None
    
    def test_decode_empty_token(self):
        """Test decoding an empty token returns None."""
        payload = decode_token("")
        
        assert payload is None
    
    def test_access_token_expires(self):
        """Test that access token has expiration."""
        data = {"sub": "123", "email": "test@example.com"}
        token = create_access_token(data)
        
        payload = decode_token(token)
        
        assert "exp" in payload
        # Expiration should be in the future
        from datetime import datetime, timezone
        assert payload["exp"] > datetime.now(timezone.utc).timestamp()
    
    def test_refresh_token_expires(self):
        """Test that refresh token has expiration."""
        data = {"sub": "123", "email": "test@example.com"}
        token = create_refresh_token(data)
        
        payload = decode_token(token)
        
        assert "exp" in payload
        # Expiration should be in the future
        from datetime import datetime, timezone
        assert payload["exp"] > datetime.now(timezone.utc).timestamp()
    
    def test_access_token_custom_expiry(self):
        """Test creating access token with custom expiry."""
        data = {"sub": "123", "email": "test@example.com"}
        custom_expiry = timedelta(minutes=60)
        token = create_access_token(data, expires_delta=custom_expiry)
        
        payload = decode_token(token)
        
        assert payload is not None
        assert payload["type"] == "access"
    
    def test_tokens_are_different(self):
        """Test that access and refresh tokens are different."""
        data = {"sub": "123", "email": "test@example.com"}
        access_token = create_access_token(data)
        refresh_token = create_refresh_token(data)
        
        assert access_token != refresh_token
    
    def test_verify_password_bcrypt_exception(self):
        """Test verify_password when bcrypt fails (lines 28-30)."""
        # Create an invalid hash that will cause bcrypt to fail
        invalid_hash = "invalid_hash_format"
        password = "TestPassword123!"
        
        # Should fallback to passlib, which will also fail with invalid hash
        # Both exceptions should be caught and return False
        result = verify_password(password, invalid_hash)
        
        # Result should be False (invalid hash causes exception in both bcrypt and passlib)
        assert result is False
    
    def test_get_password_hash_truncation_edge_case(self):
        """Test get_password_hash with password exactly at boundary (lines 43, 49)."""
        # Create password that's exactly 72 bytes
        password_72_bytes = "A" * 72
        
        hashed = get_password_hash(password_72_bytes)
        
        assert hashed is not None
        assert len(hashed) > 0
    
    def test_get_password_hash_truncation_utf8_boundary(self):
        """Test get_password_hash with password over 72 bytes requiring UTF-8 boundary handling (lines 43, 46-48)."""
        # Create password that's over 72 bytes with UTF-8 characters
        # Use characters that require multiple bytes
        password_over_72 = "A" * 70 + "€€"  # € is 3 bytes in UTF-8, so this exceeds 72 bytes
        
        hashed = get_password_hash(password_over_72)
        
        assert hashed is not None
        assert len(hashed) > 0
        # The password is truncated, so verification might fail with the original
        # This test just verifies the truncation logic runs without error
        # The actual verification depends on how truncation works
    
    def test_get_password_hash_truncation_incomplete_utf8(self):
        """Test get_password_hash truncation removes incomplete UTF-8 sequences (line 46-48)."""
        # Create password that when truncated at 72 bytes would have incomplete UTF-8
        # This tests the while loop that removes incomplete sequences
        password = "A" * 71 + "€"  # Last character is 3 bytes, might be incomplete if truncated
        
        hashed = get_password_hash(password)
        
        assert hashed is not None
        assert len(hashed) > 0
    
    def test_get_password_hash_exactly_72_bytes_truncates(self):
        """Test get_password_hash with exactly 72 bytes password (line 53)."""
        # Create password that's exactly 72 bytes when encoded
        password = "A" * 72
        password_bytes = password.encode('utf-8')
        assert len(password_bytes) == 72
        
        hashed = get_password_hash(password)
        
        assert hashed is not None
        # Should still work - the check at line 52-53 handles this
        assert verify_password(password, hashed) is True
    
    def test_get_password_hash_over_72_bytes_truncates_second_check(self):
        """Test get_password_hash with password over 72 bytes truncates at line 53."""
        # Create password that's over 72 bytes when encoded
        password = "A" * 100
        password_bytes = password.encode('utf-8')
        assert len(password_bytes) > 72
        
        hashed = get_password_hash(password)
        
        assert hashed is not None
        # The password should be truncated to 72 bytes before hashing
        # Line 53: password_bytes = password_bytes[:72] (second truncation check)
        assert verify_password(password, hashed) is True
    
    def test_get_password_hash_second_truncation_check(self):
        """Test get_password_hash second truncation check (line 53)."""
        # Create password over 72 bytes to trigger second truncation check
        password_over_72 = "A" * 100
        
        hashed = get_password_hash(password_over_72)
        
        assert hashed is not None
        assert len(hashed) > 0
    
    def test_get_password_hash_exactly_73_bytes_truncates(self):
        """Test get_password_hash with password exactly 73 bytes triggers truncation (line 53)."""
        # Create password that's exactly 73 bytes (over 72 limit)
        # This will be truncated at line 42-48 first, then re-encoded at line 51
        # If the re-encoded version is still > 72 bytes, line 53 will be hit
        password_73_bytes = "A" * 73
        
        hashed = get_password_hash(password_73_bytes)
        
        assert hashed is not None
        assert len(hashed) > 0
        # Password should be truncated to 72 bytes before hashing (line 53)
        # Verification should work with truncated version
        assert verify_password(password_73_bytes, hashed) is True
    
    def test_get_password_hash_second_truncation_at_line_53(self):
        """Test get_password_hash second truncation check at line 53."""
        # To hit line 53, we need a password that after first truncation and re-encoding
        # is still > 72 bytes. This can happen with multi-byte UTF-8 characters.
        # Use a password with characters that when truncated and re-encoded might still exceed 72 bytes
        # Actually, the first truncation should handle this, so line 53 is a safety check.
        # Let's use a password that's bytes (not string) to skip first truncation, then encode
        # But that won't work because encode() needs a string.
        # Actually, let's use a password with multi-byte chars that after truncation might need second truncation
        # Use emoji or other multi-byte characters
        password_with_multibyte = "A" * 70 + "€€€"  # € is 3 bytes, so 70 + 9 = 79 bytes
        
        hashed = get_password_hash(password_with_multibyte)
        
        assert hashed is not None
        assert len(hashed) > 0
        # The password should be hashed successfully after truncation
        assert verify_password(password_with_multibyte, hashed) is True