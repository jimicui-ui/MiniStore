"""
Unit tests for BackOfHouse service.
"""
import pytest
from domain.services.backofhouse_service import BackOfHouseService
from domain.exceptions import NotFoundError, ValidationError
from tests.fixtures.database import test_store, test_product
from domain.models.backofhouse import BackOfHouseItem, BackOfHouseMovement


@pytest.mark.unit
class TestBackOfHouseService:
    """Test BackOfHouse service."""

    def test_get_backofhouse_item_success(self, db_session, test_store, test_product):
        """Test getting back-of-house item by ID."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100,
            reserved_qty=0
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        service = BackOfHouseService(db_session)
        retrieved = service.get_backofhouse_item(item.id)
        assert retrieved.id == item.id
        assert retrieved.on_hand_qty == 100

    def test_get_backofhouse_item_not_found(self, db_session):
        """Test getting non-existent back-of-house item."""
        service = BackOfHouseService(db_session)
        with pytest.raises(NotFoundError):
            service.get_backofhouse_item(99999)

    def test_list_backofhouse_items(self, db_session, test_store, test_product):
        """Test listing back-of-house items."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        service = BackOfHouseService(db_session)
        items = service.list_backofhouse_items(store_id=test_store.id)
        assert len(items) >= 1
        assert any(i.id == item.id for i in items)

    def test_list_backofhouse_items_with_product_filter(self, db_session, test_store, test_product):
        """Test listing back-of-house items with product filter."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        service = BackOfHouseService(db_session)
        items = service.list_backofhouse_items(product_id=test_product.id)
        assert all(i.product_id == test_product.id for i in items)

    def test_update_backofhouse_item(self, db_session, test_store, test_product):
        """Test updating back-of-house item."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        service = BackOfHouseService(db_session)
        updated = service.update_backofhouse_item(item.id, on_hand_qty=150, reorder_level=20)
        assert updated.on_hand_qty == 150
        assert updated.reorder_level == 20

    def test_update_backofhouse_item_negative_qty(self, db_session, test_store, test_product):
        """Test updating with negative quantity fails."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        service = BackOfHouseService(db_session)
        with pytest.raises(ValidationError) as exc_info:
            service.update_backofhouse_item(item.id, on_hand_qty=-10)
        assert "negative" in str(exc_info.value).lower()

    def test_adjust_backofhouse(self, db_session, test_store, test_product, test_admin_user):
        """Test recording back-of-house adjustment."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        service = BackOfHouseService(db_session)
        movement = service.adjust_backofhouse(
            item.id,
            quantity_delta=10,
            reason="Stock adjustment",
            user_id=test_admin_user.id
        )
        assert movement.id is not None
        assert movement.quantity_delta == 10
        assert movement.type == "adjustment"
        db_session.refresh(item)
        assert item.on_hand_qty == 110

    def test_adjust_backofhouse_negative_delta(self, db_session, test_store, test_product):
        """Test back-of-house adjustment with negative delta."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        service = BackOfHouseService(db_session)
        service.adjust_backofhouse(item.id, quantity_delta=-20, reason="Sale")
        db_session.refresh(item)
        assert item.on_hand_qty == 80

    def test_adjust_backofhouse_below_zero(self, db_session, test_store, test_product):
        """Test back-of-house adjustment that would go below zero."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=10
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        service = BackOfHouseService(db_session)
        service.adjust_backofhouse(item.id, quantity_delta=-50, reason="Correction")
        db_session.refresh(item)
        assert item.on_hand_qty == 0

    def test_list_movements(self, db_session, test_store, test_product):
        """Test listing back-of-house movements."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        service = BackOfHouseService(db_session)
        service.adjust_backofhouse(item.id, quantity_delta=10, reason="Test")
        movements = service.list_movements(product_id=test_product.id)
        assert len(movements) >= 1

    def test_get_product_stock(self, db_session, test_store, test_product):
        """Test getting product stock status."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        service = BackOfHouseService(db_session)
        retrieved = service.get_product_stock(test_product.id, test_store.id)
        assert retrieved is not None
        assert retrieved.product_id == test_product.id

    def test_list_movements_with_store_filter(self, db_session, test_store, test_product):
        """Test listing movements with store_id filter."""
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        service = BackOfHouseService(db_session)
        service.adjust_backofhouse(item.id, quantity_delta=10, reason="Test")
        movements = service.list_movements(store_id=test_store.id)
        assert len(movements) >= 1
        assert all(m.store_id == test_store.id for m in movements)

    def test_list_movements_with_date_filters(self, db_session, test_store, test_product):
        """Test listing movements with date range filters."""
        from datetime import datetime, timezone, timedelta
        item = BackOfHouseItem(
            store_id=test_store.id,
            product_id=test_product.id,
            on_hand_qty=100
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(item)
        service = BackOfHouseService(db_session)
        service.adjust_backofhouse(item.id, quantity_delta=10, reason="Test")
        start_date = datetime.now(timezone.utc) - timedelta(days=1)
        movements = service.list_movements(product_id=test_product.id, start_date=start_date)
        assert len(movements) >= 1
        end_date = datetime.now(timezone.utc) + timedelta(days=1)
        movements = service.list_movements(product_id=test_product.id, end_date=end_date)
        assert len(movements) >= 1
