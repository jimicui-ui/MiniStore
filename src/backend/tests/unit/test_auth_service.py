"""
Unit tests for authentication service.
"""
import pytest
from unittest.mock import Mock, MagicMock
from domain.services.auth_service import AuthService
from domain.exceptions import UnauthorizedError, ValidationError
from utils.security import get_password_hash


@pytest.fixture
def mock_db():
    """Mock database session."""
    return Mock()


@pytest.fixture
def auth_service(mock_db):
    """Create auth service instance."""
    return AuthService(mock_db)


def test_authenticate_user_success(auth_service, mock_db):
    """Test successful user authentication."""
    from domain.models.user import User
    
    # Create password hash first
    password = "pass123"
    password_hash = get_password_hash(password)
    
    # Mock user
    mock_user = User(
        id=1,
        email="test@example.com",
        password_hash=password_hash,
        status="active"
    )
    
    # Mock query
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_user
    mock_db.query.return_value = mock_query
    
    # Test
    result = auth_service.authenticate_user("test@example.com", password)
    
    assert result is not None
    assert result.email == "test@example.com"


def test_authenticate_user_invalid_password(auth_service, mock_db):
    """Test authentication with invalid password."""
    from domain.models.user import User
    
    password_hash = get_password_hash("pass123")
    
    mock_user = User(
        id=1,
        email="test@example.com",
        password_hash=password_hash,
        status="active"
    )
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_user
    mock_db.query.return_value = mock_query
    
    result = auth_service.authenticate_user("test@example.com", "wrongpassword")
    
    assert result is None


def test_login_success(auth_service, mock_db):
    """Test successful login."""
    from domain.models.user import User, Role
    
    password = "pass123"
    password_hash = get_password_hash(password)
    
    mock_user = User(
        id=1,
        email="test@example.com",
        password_hash=password_hash,
        status="active",
        display_name="Test User"
    )
    mock_user.roles = [Role(name="Admin")]
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_user
    mock_db.query.return_value = mock_query
    
    result = auth_service.login("test@example.com", password)
    
    assert "access_token" in result
    assert "refresh_token" in result
    assert result["user"]["email"] == "test@example.com"


def test_login_invalid_credentials(auth_service, mock_db):
    """Test login with invalid credentials."""
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = None
    mock_db.query.return_value = mock_query
    
    with pytest.raises(UnauthorizedError):
        auth_service.login("test@example.com", "wrongpassword")

