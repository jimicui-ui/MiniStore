"""
Unit tests for authentication service.
"""
import pytest
from domain.services.auth_service import AuthService
from domain.exceptions import ValidationError, UnauthorizedError
from tests.fixtures.database import test_admin_user, test_store
from utils.security import get_password_hash


@pytest.mark.unit
class TestAuthService:
    """Test authentication service."""
    
    def test_authenticate_user_success(self, db_session, test_admin_user):
        """Test successful user authentication."""
        service = AuthService(db_session)
        
        user = service.authenticate_user(
            test_admin_user.email,
            "TestPassword123!"  # Default password from factory
        )
        
        assert user is not None
        assert user.id == test_admin_user.id
        assert user.email == test_admin_user.email
    
    def test_authenticate_user_invalid_email(self, db_session):
        """Test authentication with invalid email."""
        service = AuthService(db_session)
        
        user = service.authenticate_user("nonexistent@test.com", "password")
        
        assert user is None
    
    def test_authenticate_user_invalid_password(self, db_session, test_admin_user):
        """Test authentication with invalid password."""
        service = AuthService(db_session)
        
        user = service.authenticate_user(test_admin_user.email, "WrongPassword")
        
        assert user is None
    
    def test_authenticate_user_disabled(self, db_session, test_admin_user):
        """Test authentication with disabled user."""
        test_admin_user.status = "disabled"
        db_session.commit()
        
        service = AuthService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.authenticate_user(test_admin_user.email, "TestPassword123!")
        
        assert "disabled" in str(exc_info.value).lower()
    
    def test_authenticate_user_no_password_hash(self, db_session, test_store):
        """Test authentication when password hash is not set."""
        from domain.models.user import User
        
        user = User(
            store_id=test_store.id,
            email="nopassword@test.com",
            display_name="No Password",
            password_hash=None,
            status="active"
        )
        db_session.add(user)
        db_session.commit()
        
        service = AuthService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.authenticate_user(user.email, "password")
        
        assert "password not set" in str(exc_info.value).lower()
    
    def test_login_success(self, db_session, test_admin_user):
        """Test successful login."""
        service = AuthService(db_session)
        
        result = service.login(test_admin_user.email, "TestPassword123!")
        
        assert "access_token" in result
        assert "refresh_token" in result
        assert result["token_type"] == "bearer"
        assert "user" in result
        assert result["user"]["id"] == test_admin_user.id
        assert result["user"]["email"] == test_admin_user.email
    
    def test_login_invalid_credentials(self, db_session, test_admin_user):
        """Test login with invalid credentials."""
        service = AuthService(db_session)
        
        with pytest.raises(UnauthorizedError) as exc_info:
            service.login(test_admin_user.email, "WrongPassword")
        
        assert "invalid" in str(exc_info.value).lower()
    
    def test_refresh_access_token_success(self, db_session, test_admin_user):
        """Test successful token refresh."""
        from utils.security import create_refresh_token
        
        service = AuthService(db_session)
        refresh_token = create_refresh_token(
            data={"sub": str(test_admin_user.id), "email": test_admin_user.email}
        )
        
        result = service.refresh_access_token(refresh_token)
        
        assert "access_token" in result
        assert result["token_type"] == "bearer"
    
    def test_refresh_access_token_invalid_token(self, db_session):
        """Test refresh with invalid token."""
        service = AuthService(db_session)
        
        with pytest.raises(UnauthorizedError) as exc_info:
            service.refresh_access_token("invalid.token.here")
        
        assert "invalid refresh token" in str(exc_info.value).lower()
    
    def test_refresh_access_token_wrong_type(self, db_session, test_admin_user):
        """Test refresh with access token instead of refresh token."""
        from utils.security import create_access_token
        
        service = AuthService(db_session)
        access_token = create_access_token(
            data={"sub": str(test_admin_user.id), "email": test_admin_user.email}
        )
        
        with pytest.raises(UnauthorizedError) as exc_info:
            service.refresh_access_token(access_token)
        
        assert "invalid refresh token" in str(exc_info.value).lower()
    
    def test_refresh_access_token_inactive_user(self, db_session, test_admin_user):
        """Test refresh with inactive user."""
        from utils.security import create_refresh_token
        
        test_admin_user.status = "disabled"
        db_session.commit()
        
        service = AuthService(db_session)
        refresh_token = create_refresh_token(
            data={"sub": str(test_admin_user.id), "email": test_admin_user.email}
        )
        
        with pytest.raises(UnauthorizedError) as exc_info:
            service.refresh_access_token(refresh_token)
        
        assert "inactive" in str(exc_info.value).lower() or "not found" in str(exc_info.value).lower()
