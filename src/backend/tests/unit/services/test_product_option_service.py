"""
Unit tests for product option service.
"""
import pytest
from domain.services.product_option_service import ProductOptionService
from domain.exceptions import NotFoundError, ValidationError
from tests.fixtures.database import test_store, test_product


@pytest.mark.unit
class TestProductOptionService:
    """Test product option service."""
    
    def test_create_option_single(self, db_session, test_store, test_product):
        """Test creating single selection option."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single",
            is_required=True
        )
        
        assert option.id is not None
        assert option.selection_type == "single"
        assert option.is_required is True
    
    def test_create_option_multi(self, db_session, test_store, test_product):
        """Test creating multi selection option."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Toppings",
            selection_type="multi",
            min_select=0,
            max_select=5
        )
        
        assert option.selection_type == "multi"
        assert option.max_select == 5
    
    def test_create_option_invalid_type(self, db_session, test_store, test_product):
        """Test creating option with invalid selection type."""
        service = ProductOptionService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.create_option(
                store_id=test_store.id,
                product_id=test_product.id,
                name="Invalid",
                selection_type="invalid"
            )
        
        assert "single" in str(exc_info.value).lower() or "multi" in str(exc_info.value).lower()
    
    def test_create_option_single_min_select_invalid(self, db_session, test_store, test_product):
        """Test creating single option with min_select > 1 fails."""
        service = ProductOptionService(db_session)
        
        with pytest.raises(ValidationError):
            service.create_option(
                store_id=test_store.id,
                product_id=test_product.id,
                name="Size",
                selection_type="single",
                min_select=2  # Invalid for single
            )
    
    def test_get_option(self, db_session, test_store, test_product):
        """Test getting option by ID."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        
        # Service doesn't have get_option, so we'll verify by updating it
        # If it doesn't exist, update_option will raise NotFoundError
        retrieved = service.update_option(option.id, name=option.name)
        
        assert retrieved.id == option.id
        assert retrieved.name == option.name
    
    def test_get_option_not_found(self, db_session):
        """Test getting non-existent option."""
        service = ProductOptionService(db_session)
        
        # Service doesn't have get_option, but update_option will raise NotFoundError
        with pytest.raises(NotFoundError):
            service.update_option(99999, name="Test")
    
    def test_update_option(self, db_session, test_store, test_product):
        """Test updating option."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Original",
            selection_type="single"
        )
        
        updated = service.update_option(option.id, name="Updated", is_required=False)
        
        assert updated.name == "Updated"
        assert updated.is_required is False
    
    def test_delete_option(self, db_session, test_store, test_product):
        """Test deleting option."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="To Delete",
            selection_type="single"
        )
        
        service.delete_option(option.id)
        
        # Verify deletion by trying to update (will raise NotFoundError if deleted)
        with pytest.raises(NotFoundError):
            service.update_option(option.id, name="Test")
    
    def test_add_option_value(self, db_session, test_store, test_product):
        """Test adding option value."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        
        value = service.create_option_value(
            store_id=test_store.id,
            option_id=option.id,
            name="Large",
            price_delta=2.0
        )
        
        assert value.id is not None
        assert value.name == "Large"
        assert value.price_delta == 2.0
    
    def test_update_option_value(self, db_session, test_store, test_product):
        """Test updating option value."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        
        value = service.create_option_value(
            store_id=test_store.id,
            option_id=option.id,
            name="Original",
            price_delta=1.0
        )
        
        updated = service.update_option_value(value.id, name="Updated", price_delta=2.0)
        
        assert updated.name == "Updated"
        assert updated.price_delta == 2.0
    
    def test_delete_option_value(self, db_session, test_store, test_product):
        """Test deleting option value."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        
        value = service.create_option_value(
            store_id=test_store.id,
            option_id=option.id,
            name="To Delete",
            price_delta=1.0
        )
        
        service.delete_option_value(value.id)
        
        # Verify deletion by trying to update (will raise NotFoundError if deleted)
        with pytest.raises(NotFoundError):
            service.update_option_value(value.id, name="Test")
    
    def test_update_option_selection_type(self, db_session, test_store, test_product):
        """Test updating option selection_type."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        
        updated = service.update_option(option.id, selection_type="multi")
        
        assert updated.selection_type == "multi"
    
    def test_update_option_selection_type_invalid(self, db_session, test_store, test_product):
        """Test updating option with invalid selection_type."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        
        with pytest.raises(ValidationError):
            service.update_option(option.id, selection_type="invalid")
    
    def test_update_option_min_max_select(self, db_session, test_store, test_product):
        """Test updating option min_select and max_select."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Toppings",
            selection_type="multi"
        )
        
        updated = service.update_option(
            option.id,
            min_select=2,
            max_select=5
        )
        
        assert updated.min_select == 2
        assert updated.max_select == 5
    
    def test_update_option_sort_order(self, db_session, test_store, test_product):
        """Test updating option sort_order."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        
        updated = service.update_option(option.id, sort_order=10)
        
        assert updated.sort_order == 10
    
    def test_update_option_value_is_active(self, db_session, test_store, test_product):
        """Test updating option value is_active status."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        
        value = service.create_option_value(
            store_id=test_store.id,
            option_id=option.id,
            name="Large",
            price_delta=2.0
        )
        
        updated = service.update_option_value(value.id, is_active=False)
        
        assert updated.is_active is False
    
    def test_update_option_value_sort_order(self, db_session, test_store, test_product):
        """Test updating option value sort_order."""
        service = ProductOptionService(db_session)
        
        option = service.create_option(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        
        value = service.create_option_value(
            store_id=test_store.id,
            option_id=option.id,
            name="Large",
            price_delta=2.0
        )
        
        updated = service.update_option_value(value.id, sort_order=5)
        
        assert updated.sort_order == 5
    
    def test_delete_option_not_found(self, db_session):
        """Test deleting non-existent option (line 88)."""
        service = ProductOptionService(db_session)
        
        with pytest.raises(NotFoundError):
            service.delete_option(99999)
    
    def test_create_option_value_invalid_option_id(self, db_session, test_store):
        """Test creating option value with invalid option_id (line 105)."""
        service = ProductOptionService(db_session)
        
        with pytest.raises(NotFoundError):
            service.create_option_value(
                store_id=test_store.id,
                option_id=99999,
                name="Value",
                price_delta=1.0
            )
    
    def test_delete_option_value_not_found(self, db_session):
        """Test deleting non-existent option value (line 150)."""
        service = ProductOptionService(db_session)
        
        with pytest.raises(NotFoundError):
            service.delete_option_value(99999)
