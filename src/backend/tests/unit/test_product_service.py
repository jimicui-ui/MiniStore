"""
Unit tests for product service.
"""
import pytest
from unittest.mock import Mock, MagicMock
from decimal import Decimal
from domain.services.product_service import ProductService
from domain.exceptions import NotFoundError, ValidationError


@pytest.fixture
def mock_db():
    """Mock database session."""
    return Mock()


@pytest.fixture
def product_service(mock_db):
    """Create product service instance."""
    return ProductService(mock_db)


def test_create_product_negative_price(product_service, mock_db):
    """Test product creation with negative price."""
    with pytest.raises(ValidationError):
        product_service.create_product(
            store_id=1,
            name="Test Product",
            base_price=-10.0
        )


def test_create_product_invalid_category(product_service, mock_db):
    """Test product creation with invalid category."""
    from domain.models.product import Product
    
    # Mock category query returning None
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = None
    mock_db.query.return_value = mock_query
    
    with pytest.raises(NotFoundError):
        product_service.create_product(
            store_id=1,
            name="Test Product",
            base_price=10.0,
            category_id=999
        )


def test_update_product_negative_price(product_service, mock_db):
    """Test product update with negative price."""
    from domain.models.product import Product
    
    mock_product = Product(id=1, name="Test", base_price=10.0)
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_product
    mock_db.query.return_value = mock_query
    
    with pytest.raises(ValidationError):
        product_service.update_product(1, base_price=-5.0)

