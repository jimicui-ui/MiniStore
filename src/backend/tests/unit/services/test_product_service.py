"""
Unit tests for product service.
"""
import pytest
from domain.services.product_service import ProductService
from domain.exceptions import NotFoundError, ValidationError
from tests.fixtures.database import test_store, test_category, test_product


@pytest.mark.unit
class TestProductService:
    """Test product service."""
    
    def test_get_product_success(self, db_session, test_product):
        """Test getting product by ID."""
        service = ProductService(db_session)
        
        product = service.get_product(test_product.id)
        
        assert product.id == test_product.id
        assert product.name == test_product.name
    
    def test_get_product_not_found(self, db_session):
        """Test getting non-existent product."""
        service = ProductService(db_session)
        
        with pytest.raises(NotFoundError):
            service.get_product(99999)
    
    def test_list_products(self, db_session, test_store, test_product):
        """Test listing products."""
        service = ProductService(db_session)
        
        products, total = service.list_products(test_store.id)
        
        assert total >= 1
        assert len(products) >= 1
        assert any(p.id == test_product.id for p in products)
    
    def test_list_products_with_category_filter(self, db_session, test_store, test_category, test_product):
        """Test listing products with category filter."""
        service = ProductService(db_session)
        
        products, total = service.list_products(test_store.id, category_id=test_category.id)
        
        assert total >= 1
        assert all(p.category_id == test_category.id for p in products)
    
    def test_list_products_with_active_filter(self, db_session, test_store, test_product):
        """Test listing products with active filter."""
        service = ProductService(db_session)
        
        products, total = service.list_products(test_store.id, is_active=True)
        
        assert all(p.is_active is True for p in products)
    
    def test_list_products_with_search(self, db_session, test_store, test_product):
        """Test listing products with search."""
        service = ProductService(db_session)
        
        products, total = service.list_products(test_store.id, search=test_product.name[:3])
        
        assert total >= 1
    
    def test_create_product_success(self, db_session, test_store, test_category):
        """Test creating a product."""
        service = ProductService(db_session)
        
        product = service.create_product(
            store_id=test_store.id,
            name="New Product",
            base_price=15.99,
            category_id=test_category.id,
            description="Test description"
        )
        
        assert product.id is not None
        assert product.name == "New Product"
        # Decimal comparison - convert to float
        assert float(product.base_price) == 15.99
    
    def test_create_product_negative_price(self, db_session, test_store):
        """Test creating product with negative price fails."""
        service = ProductService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.create_product(
                store_id=test_store.id,
                name="Product",
                base_price=-10.0
            )
        
        assert "negative" in str(exc_info.value).lower()
    
    def test_create_product_invalid_category(self, db_session, test_store):
        """Test creating product with invalid category."""
        service = ProductService(db_session)
        
        with pytest.raises(NotFoundError):
            service.create_product(
                store_id=test_store.id,
                name="Product",
                base_price=10.0,
                category_id=99999
            )
    
    def test_update_product_success(self, db_session, test_product):
        """Test updating product."""
        service = ProductService(db_session)
        
        updated = service.update_product(
            test_product.id,
            name="Updated Name",
            base_price=20.0
        )
        
        assert updated.name == "Updated Name"
        assert updated.base_price == 20.0
    
    def test_update_product_not_found(self, db_session):
        """Test updating non-existent product."""
        service = ProductService(db_session)
        
        with pytest.raises(NotFoundError):
            service.update_product(99999, name="New Name")
    
    def test_delete_product(self, db_session, test_product):
        """Test deleting product."""
        service = ProductService(db_session)
        
        service.delete_product(test_product.id)
        
        # Verify product is marked as inactive
        product = service.get_product(test_product.id)
        assert product.is_active is False
    
    def test_update_product_description(self, db_session, test_product):
        """Test updating product description."""
        service = ProductService(db_session)
        
        updated = service.update_product(
            test_product.id,
            description="New description"
        )
        
        assert updated.description == "New description"
    
    def test_update_product_category(self, db_session, test_store, test_product, test_category):
        """Test updating product category."""
        from domain.models.category import Category
        from tests.fixtures.factories import create_category_data
        
        # Create another category
        category_data = create_category_data()
        other_category = Category(store_id=test_store.id, **category_data)
        db_session.add(other_category)
        db_session.commit()
        db_session.refresh(other_category)
        
        service = ProductService(db_session)
        
        updated = service.update_product(
            test_product.id,
            category_id=other_category.id
        )
        
        assert updated.category_id == other_category.id
    
    def test_update_product_category_invalid(self, db_session, test_product):
        """Test updating product with invalid category."""
        service = ProductService(db_session)
        
        with pytest.raises(NotFoundError):
            service.update_product(
                test_product.id,
                category_id=99999
            )
    
    def test_update_product_category_none(self, db_session, test_product):
        """Test that updating product with category_id=None doesn't change category."""
        service = ProductService(db_session)
        
        # The service checks `if category_id is not None:` which means
        # passing None will skip the category update block entirely
        # So category_id should remain unchanged
        original_category_id = test_product.category_id
        updated = service.update_product(
            test_product.id,
            category_id=None
        )
        
        # Category should remain unchanged when None is passed
        assert updated.category_id == original_category_id
    
    def test_update_product_base_price_negative(self, db_session, test_product):
        """Test updating product with negative price fails."""
        service = ProductService(db_session)
        
        with pytest.raises(ValidationError):
            service.update_product(
                test_product.id,
                base_price=-5.0
            )
    
    def test_update_product_image_url(self, db_session, test_product):
        """Test updating product image URL."""
        service = ProductService(db_session)
        
        updated = service.update_product(
            test_product.id,
            image_url="https://example.com/new-image.jpg"
        )
        
        assert updated.image_url == "https://example.com/new-image.jpg"
    
    def test_get_product_options(self, db_session, test_product):
        """Test getting product options."""
        service = ProductService(db_session)
        
        options = service.get_product_options(test_product.id)
        
        assert isinstance(options, list)
    
    def test_update_product_is_active(self, db_session, test_product):
        """Test updating product is_active status."""
        service = ProductService(db_session)
        
        updated = service.update_product(
            test_product.id,
            is_active=False
        )
        
        assert updated.is_active is False
        
        updated2 = service.update_product(
            test_product.id,
            is_active=True
        )
        
        assert updated2.is_active is True
