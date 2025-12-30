"""
Unit tests for inventory service.
"""
import pytest
from unittest.mock import Mock, MagicMock
from domain.services.inventory_service import InventoryService
from domain.exceptions import NotFoundError, ValidationError


@pytest.fixture
def mock_db():
    """Mock database session."""
    return Mock()


@pytest.fixture
def inventory_service(mock_db):
    """Create inventory service instance."""
    return InventoryService(mock_db)


def test_adjust_inventory_negative_quantity(inventory_service, mock_db):
    """Test inventory adjustment with negative quantity."""
    from domain.models.inventory import InventoryItem
    
    mock_item = InventoryItem(
        id=1,
        store_id=1,
        product_id=1,
        on_hand_qty=10
    )
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_item
    mock_db.query.return_value = mock_query
    
    # Adjust with negative delta
    movement = inventory_service.adjust_inventory(
        item_id=1,
        quantity_delta=-5,
        reason="Sale"
    )
    
    assert movement.quantity_delta == -5
    # on_hand_qty should be updated (10 - 5 = 5)
    assert mock_item.on_hand_qty == 5


def test_adjust_inventory_below_zero(inventory_service, mock_db):
    """Test inventory adjustment that would go below zero."""
    from domain.models.inventory import InventoryItem
    
    mock_item = InventoryItem(
        id=1,
        store_id=1,
        product_id=1,
        on_hand_qty=5
    )
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_item
    mock_db.query.return_value = mock_query
    
    # Adjust with delta that would make quantity negative
    movement = inventory_service.adjust_inventory(
        item_id=1,
        quantity_delta=-10,
        reason="Correction"
    )
    
    # Should be capped at 0
    assert mock_item.on_hand_qty == 0

