"""
Unit tests for inventory service.
"""
import pytest
from domain.services.inventory_service import InventoryService
from domain.exceptions import NotFoundError, ValidationError
from tests.fixtures.database import test_store, test_product
from domain.models.inventory import InventoryItem


@pytest.mark.unit
class TestInventoryService:
    """Test inventory service."""
    
    def test_get_inventory_item_success(self, db_session, test_store, test_product):
        """Test getting inventory item by ID."""
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        service = InventoryService(db_session)
        
        retrieved = service.get_inventory_item(item.id)
        
        assert retrieved.id == item.id
        assert retrieved.on_hand_qty == 100
    
    def test_get_inventory_item_not_found(self, db_session):
        """Test getting non-existent inventory item."""
        service = InventoryService(db_session)
        
        with pytest.raises(NotFoundError):
            service.get_inventory_item(99999)
    
    def test_list_inventory_items(self, db_session, test_store, test_product):
        """Test listing inventory items."""
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        
        service = InventoryService(db_session)
        
        items = service.list_inventory_items(store_id=test_store.id)
        
        assert len(items) >= 1
        assert any(i.id == item.id for i in items)
    
    def test_list_inventory_items_with_product_filter(self, db_session, test_store, test_product):
        """Test listing inventory items with product filter."""
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        
        service = InventoryService(db_session)
        
        items = service.list_inventory_items(product_id=test_product.id)
        
        assert all(i.product_id == test_product.id for i in items)
    
    def test_update_inventory_item(self, db_session, test_store, test_product):
        """Test updating inventory item."""
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        
        service = InventoryService(db_session)
        
        updated = service.update_inventory_item(item.id, on_hand_qty=150, reorder_level=20)
        
        assert updated.on_hand_qty == 150
        assert updated.reorder_level == 20
    
    def test_update_inventory_item_negative_qty(self, db_session, test_store, test_product):
        """Test updating inventory with negative quantity fails."""
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        
        service = InventoryService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.update_inventory_item(item.id, on_hand_qty=-10)
        
        assert "negative" in str(exc_info.value).lower()
    
    def test_adjust_inventory(self, db_session, test_store, test_product, test_admin_user):
        """Test recording inventory adjustment."""
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        service = InventoryService(db_session)
        
        movement = service.adjust_inventory(
            item.id,
            quantity_delta=10,
            reason="Stock adjustment",
            user_id=test_admin_user.id
        )
        
        assert movement.id is not None
        assert movement.quantity_delta == 10
        assert movement.type == "adjustment"
        
        # Verify inventory updated
        db_session.refresh(item)
        assert item.on_hand_qty == 110
    
    def test_adjust_inventory_negative_delta(self, db_session, test_store, test_product):
        """Test inventory adjustment with negative delta."""
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        service = InventoryService(db_session)
        
        movement = service.adjust_inventory(item.id, quantity_delta=-20, reason="Sale")
        
        db_session.refresh(item)
        assert item.on_hand_qty == 80
    
    def test_adjust_inventory_below_zero(self, db_session, test_store, test_product):
        """Test inventory adjustment that would go below zero."""
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=10
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        service = InventoryService(db_session)
        
        movement = service.adjust_inventory(item.id, quantity_delta=-50, reason="Correction")
        
        # Should be capped at 0
        db_session.refresh(item)
        assert item.on_hand_qty == 0
    
    def test_list_movements(self, db_session, test_store, test_product):
        """Test listing inventory movements."""
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        service = InventoryService(db_session)
        service.adjust_inventory(item.id, quantity_delta=10, reason="Test")
        
        movements = service.list_movements(product_id=test_product.id)
        
        assert len(movements) >= 1
    
    def test_get_product_inventory(self, db_session, test_store, test_product):
        """Test getting product inventory status."""
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        
        service = InventoryService(db_session)
        
        retrieved = service.get_product_inventory(test_product.id, test_store.id)
        
        assert retrieved is not None
        assert retrieved.product_id == test_product.id
    
    def test_list_movements_with_store_filter(self, db_session, test_store, test_product):
        """Test listing movements with store_id filter."""
        from domain.models.inventory import InventoryMovement
        from datetime import datetime, timezone
        
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        service = InventoryService(db_session)
        movement = service.adjust_inventory(item.id, quantity_delta=10, reason="Test")
        
        movements = service.list_movements(store_id=test_store.id)
        
        assert len(movements) >= 1
        assert all(m.store_id == test_store.id for m in movements)
    
    def test_list_movements_with_date_filters(self, db_session, test_store, test_product):
        """Test listing movements with date range filters."""
        from datetime import datetime, timezone, timedelta
        
        item = InventoryItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        
        service = InventoryService(db_session)
        service.adjust_inventory(item.id, quantity_delta=10, reason="Test")
        
        # Test with start_date
        start_date = datetime.now(timezone.utc) - timedelta(days=1)
        movements = service.list_movements(product_id=test_product.id, start_date=start_date)
        assert len(movements) >= 1
        
        # Test with end_date
        end_date = datetime.now(timezone.utc) + timedelta(days=1)
        movements = service.list_movements(product_id=test_product.id, end_date=end_date)
        assert len(movements) >= 1
