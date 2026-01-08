"""
Unit tests for category service.
"""
import pytest
from domain.services.category_service import CategoryService
from domain.exceptions import NotFoundError
from tests.fixtures.database import test_store, test_category


@pytest.mark.unit
class TestCategoryService:
    """Test category service."""
    
    def test_get_category_success(self, db_session, test_category):
        """Test getting category by ID."""
        service = CategoryService(db_session)
        
        category = service.get_category(test_category.id)
        
        assert category.id == test_category.id
        assert category.name == test_category.name
    
    def test_get_category_not_found(self, db_session):
        """Test getting non-existent category."""
        service = CategoryService(db_session)
        
        with pytest.raises(NotFoundError):
            service.get_category(99999)
    
    def test_list_categories(self, db_session, test_store, test_category):
        """Test listing categories."""
        service = CategoryService(db_session)
        
        categories = service.list_categories(test_store.id)
        
        assert len(categories) >= 1
        assert any(c.id == test_category.id for c in categories)
    
    def test_list_categories_with_active_filter(self, db_session, test_store, test_category):
        """Test listing categories with active filter."""
        service = CategoryService(db_session)
        
        categories = service.list_categories(test_store.id, is_active=True)
        
        assert all(c.is_active is True for c in categories)
    
    def test_create_category_success(self, db_session, test_store):
        """Test creating a category."""
        service = CategoryService(db_session)
        
        category = service.create_category(
            store_id=test_store.id,
            name="New Category",
            sort_order=1
        )
        
        assert category.id is not None
        assert category.name == "New Category"
        assert category.sort_order == 1
    
    def test_update_category_success(self, db_session, test_category):
        """Test updating category."""
        service = CategoryService(db_session)
        
        updated = service.update_category(
            test_category.id,
            name="Updated Name",
            sort_order=5
        )
        
        assert updated.name == "Updated Name"
        assert updated.sort_order == 5
    
    def test_update_category_not_found(self, db_session):
        """Test updating non-existent category."""
        service = CategoryService(db_session)
        
        with pytest.raises(NotFoundError):
            service.update_category(99999, name="New Name")
    
    def test_delete_category(self, db_session, test_category):
        """Test deleting category."""
        service = CategoryService(db_session)
        
        service.delete_category(test_category.id)
        
        # Verify category is marked as inactive
        category = service.get_category(test_category.id)
        assert category.is_active is False
    
    def test_update_category_is_active(self, db_session, test_category):
        """Test updating category is_active status."""
        service = CategoryService(db_session)
        
        updated = service.update_category(
            test_category.id,
            is_active=False
        )
        
        assert updated.is_active is False
        
        updated2 = service.update_category(
            test_category.id,
            is_active=True
        )
        
        assert updated2.is_active is True
