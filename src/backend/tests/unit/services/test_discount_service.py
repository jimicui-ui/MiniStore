"""
Unit tests for discount service.
"""
import pytest
from decimal import Decimal
from datetime import datetime, timedelta, timezone
from domain.services.discount_service import DiscountService
from domain.exceptions import ValidationError, NotFoundError
from tests.fixtures.database import test_store


@pytest.mark.unit
class TestDiscountService:
    """Test discount service."""
    
    def test_create_discount_percent(self, db_session, test_store):
        """Test creating percentage discount."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="10% Off",
            type="percent",
            value=Decimal("10.00")
        )
        
        assert discount.id is not None
        assert discount.type == "percent"
        assert discount.value == Decimal("10.00")
    
    def test_create_discount_fixed(self, db_session, test_store):
        """Test creating fixed discount."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="$5 Off",
            type="fixed",
            value=Decimal("5.00")
        )
        
        assert discount.type == "fixed"
        assert discount.value == Decimal("5.00")
    
    def test_create_discount_invalid_type(self, db_session, test_store):
        """Test creating discount with invalid type."""
        service = DiscountService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.create_discount(
                store_id=test_store.id,
                name="Invalid",
                type="invalid",
                value=Decimal("10.00")
            )
        
        assert "percent" in str(exc_info.value).lower() or "fixed" in str(exc_info.value).lower()
    
    def test_create_discount_negative_value(self, db_session, test_store):
        """Test creating discount with negative value."""
        service = DiscountService(db_session)
        
        with pytest.raises(ValidationError):
            service.create_discount(
                store_id=test_store.id,
                name="Invalid",
                type="percent",
                value=Decimal("-10.00")
            )
    
    def test_create_discount_percent_over_100(self, db_session, test_store):
        """Test creating percentage discount over 100%."""
        service = DiscountService(db_session)
        
        with pytest.raises(ValidationError):
            service.create_discount(
                store_id=test_store.id,
                name="Invalid",
                type="percent",
                value=Decimal("150.00")
            )
    
    def test_get_discount_success(self, db_session, test_store):
        """Test getting discount by ID."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Test Discount",
            type="percent",
            value=Decimal("10.00")
        )
        
        retrieved = service.get_discount(discount.id)
        
        assert retrieved.id == discount.id
        assert retrieved.name == discount.name
    
    def test_get_discount_not_found(self, db_session):
        """Test getting non-existent discount."""
        service = DiscountService(db_session)
        
        with pytest.raises(NotFoundError):
            service.get_discount(99999)
    
    def test_list_discounts(self, db_session, test_store):
        """Test listing discounts."""
        service = DiscountService(db_session)
        
        # Create discounts
        service.create_discount(test_store.id, "Discount 1", "percent", Decimal("10.00"))
        service.create_discount(test_store.id, "Discount 2", "fixed", Decimal("5.00"))
        
        discounts = service.list_discounts(store_id=test_store.id)
        
        assert len(discounts) >= 2
    
    def test_list_discounts_active_filter(self, db_session, test_store):
        """Test listing discounts with active filter."""
        service = DiscountService(db_session)
        
        active = service.create_discount(test_store.id, "Active", "percent", Decimal("10.00"), is_active=True)
        inactive = service.create_discount(test_store.id, "Inactive", "percent", Decimal("10.00"), is_active=False)
        
        active_discounts = service.list_discounts(store_id=test_store.id, is_active=True)
        
        assert all(d.is_active is True for d in active_discounts)
    
    def test_update_discount(self, db_session, test_store):
        """Test updating discount."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Original",
            type="percent",
            value=Decimal("10.00")
        )
        
        updated = service.update_discount(discount.id, name="Updated", value=Decimal("15.00"))
        
        assert updated.name == "Updated"
        assert updated.value == Decimal("15.00")
    
    def test_delete_discount(self, db_session, test_store):
        """Test deleting discount."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="To Delete",
            type="percent",
            value=Decimal("10.00")
        )
        
        service.delete_discount(discount.id)
        
        # Verify discount is marked as inactive
        retrieved = service.get_discount(discount.id)
        assert retrieved.is_active is False
    
    def test_validate_discount_success(self, db_session, test_store, test_product):
        """Test validating valid discount."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Valid Discount",
            type="percent",
            value=Decimal("10.00"),
            is_active=True,
            start_at=datetime.now(timezone.utc) - timedelta(days=1),
            end_at=datetime.now(timezone.utc) + timedelta(days=1)
        )
        
        validated = service.validate_discount(discount.id, [test_product.id], test_store.id)
        
        assert validated.id == discount.id
    
    def test_validate_discount_inactive(self, db_session, test_store, test_product):
        """Test validating inactive discount fails."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Inactive",
            type="percent",
            value=Decimal("10.00"),
            is_active=False
        )
        
        with pytest.raises(ValidationError) as exc_info:
            service.validate_discount(discount.id, [test_product.id], test_store.id)
        
        assert "inactive" in str(exc_info.value).lower()
    
    def test_validate_discount_expired(self, db_session, test_store, test_product):
        """Test validating expired discount fails."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Expired",
            type="percent",
            value=Decimal("10.00"),
            is_active=True,
            end_at=datetime.now(timezone.utc) - timedelta(days=1)  # Expired
        )
        
        with pytest.raises(ValidationError) as exc_info:
            service.validate_discount(discount.id, [test_product.id], test_store.id)
        
        assert "expired" in str(exc_info.value).lower()
    
    def test_calculate_discount_amount_percent(self, db_session, test_store):
        """Test calculating percentage discount amount."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="10% Off",
            type="percent",
            value=Decimal("10.00")
        )
        
        amount = service.calculate_discount_amount(discount, Decimal("100.00"))
        
        assert amount == Decimal("10.00")
    
    def test_calculate_discount_amount_fixed(self, db_session, test_store):
        """Test calculating fixed discount amount."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="$5 Off",
            type="fixed",
            value=Decimal("5.00")
        )
        
        amount = service.calculate_discount_amount(discount, Decimal("100.00"))
        
        assert amount == Decimal("5.00")
    
    def test_calculate_discount_amount_exceeds_subtotal(self, db_session, test_store):
        """Test discount amount doesn't exceed subtotal."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="$100 Off",
            type="fixed",
            value=Decimal("100.00")
        )
        
        amount = service.calculate_discount_amount(discount, Decimal("50.00"))
        
        assert amount == Decimal("50.00")  # Capped at subtotal
    
    def test_validate_discount_not_started(self, db_session, test_store, test_product):
        """Test validating discount that hasn't started yet fails."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Future Discount",
            type="percent",
            value=Decimal("10.00"),
            is_active=True,
            start_at=datetime.now(timezone.utc) + timedelta(days=1)  # Starts tomorrow
        )
        
        with pytest.raises(ValidationError) as exc_info:
            service.validate_discount(discount.id, [test_product.id], test_store.id)
        
        assert "not started" in str(exc_info.value).lower() or "started yet" in str(exc_info.value).lower()
    
    def test_validate_discount_zero_value(self, db_session, test_store, test_product):
        """Test validating discount with zero value fails."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Zero Discount",
            type="percent",
            value=Decimal("10.00"),
            is_active=True
        )
        # Manually set value to 0 to test validation
        discount.value = Decimal("0.00")
        db_session.commit()
        
        with pytest.raises(ValidationError) as exc_info:
            service.validate_discount(discount.id, [test_product.id], test_store.id)
        
        assert "greater than 0" in str(exc_info.value).lower()
    
    def test_validate_discount_wrong_store(self, db_session, test_store, test_product):
        """Test validating discount with wrong store_id fails."""
        from domain.models.store import Store
        from tests.fixtures.factories import create_store_data
        
        # Create another store
        other_store_data = create_store_data()
        other_store = Store(**other_store_data)
        db_session.add(other_store)
        db_session.commit()
        db_session.refresh(other_store)
        
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=other_store.id,
            name="Other Store Discount",
            type="percent",
            value=Decimal("10.00"),
            is_active=True
        )
        
        with pytest.raises(NotFoundError):
            service.validate_discount(discount.id, [test_product.id], test_store.id)
    
    def test_validate_discount_with_product_target(self, db_session, test_store, test_product):
        """Test validating discount with product target."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Product Discount",
            type="percent",
            value=Decimal("10.00"),
            is_active=True,
            targets=[{"target_type": "product", "target_id": test_product.id}]
        )
        
        validated = service.validate_discount(discount.id, [test_product.id], test_store.id)
        assert validated.id == discount.id
    
    def test_validate_discount_with_order_target(self, db_session, test_store, test_product):
        """Test validating discount with order target."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Order Discount",
            type="percent",
            value=Decimal("10.00"),
            is_active=True,
            targets=[{"target_type": "order", "target_id": None}]
        )
        
        validated = service.validate_discount(discount.id, [test_product.id], test_store.id)
        assert validated.id == discount.id
    
    def test_validate_discount_target_not_applicable(self, db_session, test_store, test_product):
        """Test validating discount that doesn't apply to products fails."""
        from domain.models.product import Product
        from tests.fixtures.factories import create_product_data
        
        # Create another product
        other_product_data = create_product_data()
        other_product = Product(
            store_id=test_store.id,
            category_id=test_product.category_id,
            **other_product_data
        )
        db_session.add(other_product)
        db_session.commit()
        db_session.refresh(other_product)
        
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Specific Product Discount",
            type="percent",
            value=Decimal("10.00"),
            is_active=True,
            targets=[{"target_type": "product", "target_id": other_product.id}]
        )
        
        # Should fail because test_product is not in the order
        with pytest.raises(ValidationError) as exc_info:
            service.validate_discount(discount.id, [test_product.id], test_store.id)
        
        assert "does not apply" in str(exc_info.value).lower()
    
    def test_update_discount_invalid_type(self, db_session, test_store):
        """Test updating discount with invalid type."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Test",
            type="percent",
            value=Decimal("10.00")
        )
        
        with pytest.raises(ValidationError):
            service.update_discount(discount.id, type="invalid")
    
    def test_update_discount_invalid_value(self, db_session, test_store):
        """Test updating discount with invalid value."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Test",
            type="percent",
            value=Decimal("10.00")
        )
        
        with pytest.raises(ValidationError):
            service.update_discount(discount.id, value=Decimal("-5.00"))
    
    def test_update_discount_percent_over_100(self, db_session, test_store):
        """Test updating discount to percent over 100%."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Test",
            type="percent",
            value=Decimal("10.00")
        )
        
        with pytest.raises(ValidationError):
            service.update_discount(discount.id, value=Decimal("150.00"))
    
    def test_update_discount_change_to_percent_over_100(self, db_session, test_store):
        """Test updating fixed discount to percent with value over 100%."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Test",
            type="fixed",
            value=Decimal("10.00")
        )
        
        # Change type to percent and set value over 100
        with pytest.raises(ValidationError):
            service.update_discount(discount.id, type="percent", value=Decimal("150.00"))
    
    def test_update_discount_is_active(self, db_session, test_store):
        """Test updating discount is_active status."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Test",
            type="percent",
            value=Decimal("10.00"),
            is_active=True
        )
        
        updated = service.update_discount(discount.id, is_active=False)
        assert updated.is_active is False
        
        updated2 = service.update_discount(discount.id, is_active=True)
        assert updated2.is_active is True
    
    def test_update_discount_start_at(self, db_session, test_store):
        """Test updating discount start_at date."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Test",
            type="percent",
            value=Decimal("10.00")
        )
        
        new_start = datetime.now(timezone.utc) + timedelta(days=2)
        updated = service.update_discount(discount.id, start_at=new_start)
        
        assert updated.start_at is not None
    
    def test_update_discount_end_at(self, db_session, test_store):
        """Test updating discount end_at date."""
        service = DiscountService(db_session)
        
        discount = service.create_discount(
            store_id=test_store.id,
            name="Test",
            type="percent",
            value=Decimal("10.00")
        )
        
        new_end = datetime.now(timezone.utc) + timedelta(days=5)
        updated = service.update_discount(discount.id, end_at=new_end)
        
        assert updated.end_at is not None
