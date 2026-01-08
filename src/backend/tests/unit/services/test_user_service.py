"""
Unit tests for user service.
"""
import pytest
from domain.services.user_service import UserService
from domain.exceptions import NotFoundError, ValidationError
from tests.fixtures.database import test_store, test_role_admin, test_admin_user


@pytest.mark.unit
class TestUserService:
    """Test user service."""
    
    def test_get_user_success(self, db_session, test_admin_user):
        """Test getting user by ID."""
        service = UserService(db_session)
        
        user = service.get_user(test_admin_user.id)
        
        assert user.id == test_admin_user.id
        assert user.email == test_admin_user.email
    
    def test_get_user_not_found(self, db_session):
        """Test getting non-existent user."""
        service = UserService(db_session)
        
        with pytest.raises(NotFoundError):
            service.get_user(99999)
    
    def test_list_users(self, db_session, test_store, test_admin_user):
        """Test listing users."""
        service = UserService(db_session)
        
        users, total = service.list_users(store_id=test_store.id)
        
        assert total >= 1
        assert len(users) >= 1
        assert any(u.id == test_admin_user.id for u in users)
    
    def test_list_users_with_status_filter(self, db_session, test_store, test_admin_user):
        """Test listing users with status filter."""
        service = UserService(db_session)
        
        users, total = service.list_users(store_id=test_store.id, status="active")
        
        assert all(u.status == "active" for u in users)
    
    def test_create_user_success(self, db_session, test_store):
        """Test creating a user."""
        service = UserService(db_session)
        
        user = service.create_user(
            store_id=test_store.id,
            email="newuser@test.com",
            display_name="New User",
            password="Password123!",
            status="active"
        )
        
        assert user.id is not None
        assert user.email == "newuser@test.com"
        assert user.password_hash is not None
    
    def test_create_user_duplicate_email(self, db_session, test_store, test_admin_user):
        """Test creating user with duplicate email fails."""
        service = UserService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.create_user(
                store_id=test_store.id,
                email=test_admin_user.email,  # Duplicate
                display_name="Duplicate",
                password="Password123!"
            )
        
        assert "already exists" in str(exc_info.value).lower()
    
    def test_update_user_success(self, db_session, test_admin_user):
        """Test updating user."""
        service = UserService(db_session)
        
        updated = service.update_user(
            test_admin_user.id,
            display_name="Updated Name"
        )
        
        assert updated.display_name == "Updated Name"
    
    def test_update_user_email(self, db_session, test_admin_user):
        """Test updating user email."""
        service = UserService(db_session)
        
        updated = service.update_user(
            test_admin_user.id,
            email="updated@test.com"
        )
        
        assert updated.email == "updated@test.com"
    
    def test_update_user_invalid_status(self, db_session, test_admin_user):
        """Test updating user with invalid status."""
        service = UserService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.update_user(
                test_admin_user.id,
                status="invalid"
            )
        
        assert "active" in str(exc_info.value).lower() or "disabled" in str(exc_info.value).lower()
    
    def test_delete_user(self, db_session, test_admin_user):
        """Test deleting user."""
        service = UserService(db_session)
        
        service.delete_user(test_admin_user.id)
        
        # Verify user is marked as disabled
        user = service.get_user(test_admin_user.id)
        assert user.status == "disabled"
    
    def test_assign_roles(self, db_session, test_admin_user, test_role_admin):
        """Test assigning roles to user."""
        service = UserService(db_session)
        
        user = service.assign_roles(test_admin_user.id, [test_role_admin.id])
        
        assert len(user.roles) >= 1
        assert any(r.id == test_role_admin.id for r in user.roles)
    
    def test_assign_roles_invalid(self, db_session, test_admin_user):
        """Test assigning invalid roles fails."""
        service = UserService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.assign_roles(test_admin_user.id, [99999])
        
        assert "not found" in str(exc_info.value).lower()
    
    def test_get_user_roles(self, db_session, test_admin_user):
        """Test getting user roles."""
        service = UserService(db_session)
        
        roles = service.get_user_roles(test_admin_user.id)
        
        assert isinstance(roles, list)
    
    def test_list_users_with_role_filter(self, db_session, test_store, test_admin_user, test_role_admin):
        """Test listing users with role_id filter."""
        service = UserService(db_session)
        
        users, total = service.list_users(store_id=test_store.id, role_id=test_role_admin.id)
        
        assert total >= 1
        assert all(any(r.id == test_role_admin.id for r in u.roles) for u in users)
    
    def test_update_user_duplicate_email(self, db_session, test_store, test_admin_user):
        """Test updating user with duplicate email fails (line 101)."""
        from domain.models.user import User
        from utils.security import get_password_hash
        
        # Create another user
        other_user = User(
            store_id=test_store.id,
            email="other@test.com",
            display_name="Other User",
            password_hash=get_password_hash("password")
        )
        db_session.add(other_user)
        db_session.commit()
        db_session.refresh(other_user)
        
        service = UserService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.update_user(
                test_admin_user.id,
                email=other_user.email  # Duplicate email
            )
        
        assert "already exists" in str(exc_info.value).lower()
    
    def test_update_user_invalid_status_value(self, db_session, test_admin_user):
        """Test updating user with invalid status value (line 106)."""
        service = UserService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.update_user(
                test_admin_user.id,
                status="invalid_status"
            )
        
        assert "active" in str(exc_info.value).lower() or "disabled" in str(exc_info.value).lower()
    
    def test_update_user_status_valid(self, db_session, test_admin_user):
        """Test updating user with valid status (line 106)."""
        service = UserService(db_session)
        
        updated = service.update_user(
            test_admin_user.id,
            status="disabled"
        )
        
        assert updated.status == "disabled"
        
        updated2 = service.update_user(
            test_admin_user.id,
            status="active"
        )
        
        assert updated2.status == "active"
