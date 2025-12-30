"""
Unit tests for store service.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, time
from domain.services.store_service import StoreService
from domain.exceptions import NotFoundError, ValidationError


@pytest.fixture
def mock_db():
    """Mock database session."""
    return Mock()


@pytest.fixture
def store_service(mock_db):
    """Create store service instance."""
    return StoreService(mock_db)


def test_get_store_success(store_service, mock_db):
    """Test successful store retrieval."""
    from domain.models.store import Store
    
    mock_store = Store(
        id=1,
        name="Test Store",
        timezone="America/New_York",
        currency="USD",
        tax_rate=0.10,
        is_open=True
    )
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_store
    mock_db.query.return_value = mock_query
    
    result = store_service.get_store(1)
    
    assert result.id == 1
    assert result.name == "Test Store"


def test_get_store_not_found(store_service, mock_db):
    """Test store not found."""
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = None
    mock_db.query.return_value = mock_query
    
    with pytest.raises(NotFoundError):
        store_service.get_store(999)


def test_update_store_tax_rate_validation(store_service, mock_db):
    """Test tax rate validation."""
    from domain.models.store import Store
    
    mock_store = Store(id=1, name="Test Store", tax_rate=0.10)
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_store
    mock_db.query.return_value = mock_query
    
    # Test invalid tax rate (> 1)
    with pytest.raises(ValidationError):
        store_service.update_store(1, tax_rate=1.5)
    
    # Test invalid tax rate (< 0)
    with pytest.raises(ValidationError):
        store_service.update_store(1, tax_rate=-0.1)


def test_is_store_open_closed_flag(store_service, mock_db):
    """Test store open check with is_open flag."""
    from domain.models.store import Store
    
    mock_store = Store(
        id=1,
        name="Test Store",
        timezone="America/New_York",
        is_open=False
    )
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_store
    mock_db.query.return_value = mock_query
    
    result = store_service.is_store_open(1)
    assert result is False

