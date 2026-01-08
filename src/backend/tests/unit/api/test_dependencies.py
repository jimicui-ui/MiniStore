"""
Unit tests for API dependencies (authentication and authorization).
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from fastapi import HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from api.dependencies import (
    get_current_user,
    get_current_active_user,
    require_role,
    require_admin,
    require_cashier_or_admin
)
from domain.models.user import User, Role
from domain.exceptions import UnauthorizedError
from tests.fixtures.database import test_store, test_admin_user, test_role_admin


@pytest.mark.unit
class TestGetCurrentUser:
    """Test get_current_user dependency."""
    
    def test_get_current_user_no_credentials(self, db_session):
        """Test get_current_user with no credentials."""
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(credentials=None, db=db_session)
        
        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Authentication required" in exc_info.value.detail
    
    def test_get_current_user_invalid_token(self, db_session):
        """Test get_current_user with invalid token."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="invalid_token"
        )
        
        with patch('api.dependencies.decode_token', return_value=None):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(credentials=credentials, db=db_session)
            
            assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
            assert "Invalid authentication credentials" in exc_info.value.detail
    
    def test_get_current_user_no_user_id_in_payload(self, db_session):
        """Test get_current_user with token missing user ID."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        with patch('api.dependencies.decode_token', return_value={}):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(credentials=credentials, db=db_session)
            
            assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
            assert "Invalid token payload" in exc_info.value.detail
    
    def test_get_current_user_string_user_id(self, db_session, test_admin_user):
        """Test get_current_user with string user ID in token."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        with patch('api.dependencies.decode_token', return_value={"sub": str(test_admin_user.id)}):
            user = get_current_user(credentials=credentials, db=db_session)
            assert user.id == test_admin_user.id
    
    def test_get_current_user_invalid_string_user_id(self, db_session):
        """Test get_current_user with invalid string user ID."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        with patch('api.dependencies.decode_token', return_value={"sub": "not_a_number"}):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(credentials=credentials, db=db_session)
            
            assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
            assert "Invalid token payload" in exc_info.value.detail
    
    def test_get_current_user_not_found(self, db_session):
        """Test get_current_user with user not found in database."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        with patch('api.dependencies.decode_token', return_value={"sub": 99999}):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(credentials=credentials, db=db_session)
            
            assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
            assert "User not found" in exc_info.value.detail
    
    def test_get_current_user_disabled(self, db_session, test_admin_user):
        """Test get_current_user with disabled user."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        # Disable user
        test_admin_user.status = "disabled"
        db_session.commit()
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            with pytest.raises(HTTPException) as exc_info:
                get_current_user(credentials=credentials, db=db_session)
            
            assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
            assert "User account is disabled" in exc_info.value.detail
    
    def test_get_current_user_success(self, db_session, test_admin_user):
        """Test get_current_user with valid credentials."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            user = get_current_user(credentials=credentials, db=db_session)
            assert user.id == test_admin_user.id
            assert user.status == "active"
    
    def test_get_current_user_with_roles(self, db_session, test_admin_user, test_role_admin):
        """Test get_current_user loads user roles."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        # Assign role to user via the association table
        from domain.models.user import user_roles_table
        # Use the relationship properly
        if test_role_admin not in test_admin_user.roles:
            test_admin_user.roles.append(test_role_admin)
        db_session.commit()
        db_session.refresh(test_admin_user)
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            user = get_current_user(credentials=credentials, db=db_session)
            # Roles should be loaded via joinedload
            roles_list = list(user.roles)
            assert len(roles_list) >= 1
            assert any(role.name == "Admin" for role in roles_list)


@pytest.mark.unit
class TestGetCurrentActiveUser:
    """Test get_current_active_user dependency."""
    
    def test_get_current_active_user(self, db_session, test_admin_user):
        """Test get_current_active_user returns active user."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            user = get_current_active_user(
                current_user=get_current_user(credentials=credentials, db=db_session)
            )
            assert user.id == test_admin_user.id


@pytest.mark.unit
class TestRequireRole:
    """Test require_role dependency factory."""
    
    def test_require_role_success(self, db_session, test_admin_user, test_role_admin):
        """Test require_role with user having required role."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        # Assign role to user
        if test_role_admin not in test_admin_user.roles:
            test_admin_user.roles.append(test_role_admin)
        db_session.commit()
        db_session.refresh(test_admin_user)
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            current_user = get_current_user(credentials=credentials, db=db_session)
            # require_role returns a function that takes current_user
            role_checker = require_role("Admin")
            user = role_checker(current_user=current_user)
            assert user.id == test_admin_user.id
    
    def test_require_role_failure(self, db_session, test_admin_user):
        """Test require_role with user not having required role."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            current_user = get_current_user(credentials=credentials, db=db_session)
            role_checker = require_role("Cashier")
            
            with pytest.raises(HTTPException) as exc_info:
                role_checker(current_user=current_user)
            
            assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
            assert "Requires Cashier role" in exc_info.value.detail


@pytest.mark.unit
class TestRequireAdmin:
    """Test require_admin dependency."""
    
    def test_require_admin_success(self, db_session, test_admin_user, test_role_admin):
        """Test require_admin with admin user."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        # Assign admin role
        if test_role_admin not in test_admin_user.roles:
            test_admin_user.roles.append(test_role_admin)
        db_session.commit()
        db_session.refresh(test_admin_user)
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            current_user = get_current_user(credentials=credentials, db=db_session)
            user = require_admin(current_user=current_user)
            assert user.id == test_admin_user.id
    
    def test_require_admin_failure(self, db_session, test_admin_user):
        """Test require_admin with non-admin user."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        # Ensure user has no admin role
        test_admin_user.roles.clear()
        db_session.commit()
        db_session.refresh(test_admin_user)
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            current_user = get_current_user(credentials=credentials, db=db_session)
            
            with pytest.raises(HTTPException) as exc_info:
                require_admin(current_user=current_user)
            
            assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
            assert "Requires Admin role" in exc_info.value.detail


@pytest.mark.unit
class TestRequireCashierOrAdmin:
    """Test require_cashier_or_admin dependency."""
    
    def test_require_cashier_or_admin_with_admin(self, db_session, test_admin_user, test_role_admin):
        """Test require_cashier_or_admin with admin user."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        # Assign admin role
        if test_role_admin not in test_admin_user.roles:
            test_admin_user.roles.append(test_role_admin)
        db_session.commit()
        db_session.refresh(test_admin_user)
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            current_user = get_current_user(credentials=credentials, db=db_session)
            user = require_cashier_or_admin(current_user=current_user)
            assert user.id == test_admin_user.id
    
    def test_require_cashier_or_admin_with_cashier(self, db_session, test_admin_user):
        """Test require_cashier_or_admin with cashier user."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        # Create and assign cashier role
        cashier_role = Role(store_id=test_admin_user.store_id, name="Cashier")
        db_session.add(cashier_role)
        db_session.flush()
        test_admin_user.roles.append(cashier_role)
        db_session.commit()
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            current_user = get_current_user(credentials=credentials, db=db_session)
            user = require_cashier_or_admin(current_user=current_user)
            assert user.id == test_admin_user.id
    
    def test_require_cashier_or_admin_with_inventory_staff(self, db_session, test_admin_user):
        """Test require_cashier_or_admin with inventory staff user."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        # Create and assign inventory staff role
        inventory_role = Role(store_id=test_admin_user.store_id, name="InventoryStaff")
        db_session.add(inventory_role)
        db_session.flush()
        test_admin_user.roles.append(inventory_role)
        db_session.commit()
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            current_user = get_current_user(credentials=credentials, db=db_session)
            user = require_cashier_or_admin(current_user=current_user)
            assert user.id == test_admin_user.id
    
    def test_require_cashier_or_admin_failure(self, db_session, test_admin_user):
        """Test require_cashier_or_admin with user having no allowed roles (line 112)."""
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="token"
        )
        
        # Ensure user has no allowed roles
        test_admin_user.roles.clear()
        db_session.commit()
        db_session.refresh(test_admin_user)
        
        with patch('api.dependencies.decode_token', return_value={"sub": test_admin_user.id}):
            current_user = get_current_user(credentials=credentials, db=db_session)
            
            with pytest.raises(HTTPException) as exc_info:
                require_cashier_or_admin(current_user=current_user)
            
            assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
            assert "Requires one of" in exc_info.value.detail
            # Verify line 112 is hit - the exception should include role names
            assert "User has roles:" in exc_info.value.detail or "Admin" in exc_info.value.detail or "Cashier" in exc_info.value.detail