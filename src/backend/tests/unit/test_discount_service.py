"""
Unit tests for discount service.
"""
import pytest
from unittest.mock import Mock, MagicMock
from decimal import Decimal
from datetime import datetime, timedelta, timezone
from domain.services.discount_service import DiscountService
from domain.exceptions import NotFoundError, ValidationError


@pytest.fixture
def mock_db():
    """Mock database session."""
    return Mock()


@pytest.fixture
def discount_service(mock_db):
    """Create discount service instance."""
    return DiscountService(mock_db)


def test_calculate_discount_amount_percent(discount_service):
    """Test percentage discount calculation."""
    from domain.models.discount import Discount
    
    discount = Discount(
        id=1,
        type="percent",
        value=Decimal("10.00")
    )
    
    amount = discount_service.calculate_discount_amount(discount, Decimal("100.00"))
    assert amount == Decimal("10.00")


def test_calculate_discount_amount_fixed(discount_service):
    """Test fixed amount discount calculation."""
    from domain.models.discount import Discount
    
    discount = Discount(
        id=1,
        type="fixed",
        value=Decimal("5.00")
    )
    
    amount = discount_service.calculate_discount_amount(discount, Decimal("100.00"))
    assert amount == Decimal("5.00")


def test_calculate_discount_amount_exceeds_subtotal(discount_service):
    """Test discount amount doesn't exceed subtotal."""
    from domain.models.discount import Discount
    
    discount = Discount(
        id=1,
        type="fixed",
        value=Decimal("150.00")
    )
    
    amount = discount_service.calculate_discount_amount(discount, Decimal("100.00"))
    assert amount == Decimal("100.00")  # Should be capped at subtotal


def test_validate_discount_expired(discount_service, mock_db):
    """Test validation of expired discount."""
    from domain.models.discount import Discount
    
    mock_discount = Discount(
        id=1,
        store_id=1,
        is_active=True,
        start_at=None,
        end_at=datetime.now(timezone.utc) - timedelta(days=1)
    )
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_discount
    mock_db.query.return_value = mock_query
    
    with pytest.raises(ValidationError, match="expired"):
        discount_service.validate_discount(1, [1], 1)


def test_validate_discount_not_found(discount_service, mock_db):
    """Test validation of non-existent discount."""
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = None
    mock_db.query.return_value = mock_query
    
    with pytest.raises(NotFoundError):
        discount_service.validate_discount(999, [1], 1)


def test_validate_discount_inactive(discount_service, mock_db):
    """Test validation of inactive discount."""
    from domain.models.discount import Discount
    
    mock_discount = Discount(
        id=1,
        store_id=1,
        is_active=False,
        start_at=None,
        end_at=None
    )
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_discount
    mock_db.query.return_value = mock_query
    
    with pytest.raises(ValidationError, match="inactive"):
        discount_service.validate_discount(1, [1], 1)


def test_validate_discount_not_started(discount_service, mock_db):
    """Test validation of discount that hasn't started yet."""
    from domain.models.discount import Discount
    
    mock_discount = Discount(
        id=1,
        store_id=1,
        is_active=True,
        start_at=datetime.now(timezone.utc) + timedelta(days=1),
        end_at=None
    )
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_discount
    mock_db.query.return_value = mock_query
    
    with pytest.raises(ValidationError, match="not yet active"):
        discount_service.validate_discount(1, [1], 1)


def test_calculate_discount_amount_percent_100(discount_service):
    """Test 100% percentage discount."""
    from domain.models.discount import Discount
    
    discount = Discount(
        id=1,
        type="percent",
        value=Decimal("100.00")
    )
    
    amount = discount_service.calculate_discount_amount(discount, Decimal("100.00"))
    assert amount == Decimal("100.00")


def test_calculate_discount_amount_percent_over_100(discount_service):
    """Test percentage discount over 100% (should cap at subtotal)."""
    from domain.models.discount import Discount
    
    discount = Discount(
        id=1,
        type="percent",
        value=Decimal("150.00")  # Over 100%
    )
    
    amount = discount_service.calculate_discount_amount(discount, Decimal("100.00"))
    # Should calculate 150% but cap at 100.00
    assert amount == Decimal("100.00")


def test_list_discounts(discount_service, mock_db):
    """Test listing discounts."""
    from domain.models.discount import Discount
    
    mock_discount1 = Discount(id=1, store_id=1, is_active=True)
    mock_discount2 = Discount(id=2, store_id=1, is_active=False)
    
    mock_query = MagicMock()
    mock_query.filter.return_value.order_by.return_value.all.return_value = [mock_discount1, mock_discount2]
    mock_db.query.return_value = mock_query
    
    discounts = discount_service.list_discounts(store_id=1)
    assert len(discounts) == 2


def test_list_discounts_with_active_filter(discount_service, mock_db):
    """Test listing discounts with active filter."""
    from domain.models.discount import Discount
    
    mock_discount = Discount(id=1, store_id=1, is_active=True)
    
    mock_query = MagicMock()
    mock_query.filter.return_value.order_by.return_value.all.return_value = [mock_discount]
    mock_db.query.return_value = mock_query
    
    discounts = discount_service.list_discounts(store_id=1, is_active=True)
    assert len(discounts) == 1


def test_get_discount_not_found(discount_service, mock_db):
    """Test getting non-existent discount."""
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = None
    mock_db.query.return_value = mock_query
    
    with pytest.raises(NotFoundError):
        discount_service.get_discount(999)


def test_update_discount_success(discount_service, mock_db):
    """Test updating discount."""
    from domain.models.discount import Discount
    
    mock_discount = Discount(
        id=1,
        store_id=1,
        name="Original",
        type="percent",
        value=Decimal("10.00"),
        is_active=True
    )
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_discount
    mock_db.query.return_value = mock_query
    
    updated = discount_service.update_discount(
        1,
        name="Updated",
        value=Decimal("15.00")
    )
    
    assert updated.name == "Updated"
    assert updated.value == Decimal("15.00")


def test_delete_discount(discount_service, mock_db):
    """Test deleting (disabling) discount."""
    from domain.models.discount import Discount
    
    mock_discount = Discount(id=1, store_id=1, is_active=True)
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_discount
    mock_db.query.return_value = mock_query
    
    discount_service.delete_discount(1)
    assert mock_discount.is_active is False


def test_validate_discount_success(db_session, test_store):
    """Test validating discount."""
    from domain.services.discount_service import DiscountService
    from domain.models.discount import Discount
    from decimal import Decimal
    
    discount = Discount(
        store_id=test_store.id,
        name="Test Discount",
        type="percent",
        value=Decimal("10.00"),
        is_active=True
    )
    db_session.add(discount)
    db_session.commit()
    db_session.refresh(discount)
    
    service = DiscountService(db_session)
    validated = service.validate_discount(discount.id, [1, 2], test_store.id)
    
    assert validated.id == discount.id


def test_validate_discount_not_found(db_session, test_store):
    """Test validating non-existent discount."""
    from domain.services.discount_service import DiscountService
    from domain.exceptions import NotFoundError
    
    service = DiscountService(db_session)
    
    with pytest.raises(NotFoundError):
        service.validate_discount(999, [1, 2], test_store.id)


def test_validate_discount_inactive(db_session, test_store):
    """Test validating inactive discount."""
    from domain.services.discount_service import DiscountService
    from domain.models.discount import Discount
    from domain.exceptions import BusinessRuleError
    from decimal import Decimal
    
    discount = Discount(
        store_id=test_store.id,
        name="Test Discount",
        type="percent",
        value=Decimal("10.00"),
        is_active=False
    )
    db_session.add(discount)
    db_session.commit()
    db_session.refresh(discount)
    
    service = DiscountService(db_session)
    
    with pytest.raises(BusinessRuleError):
        service.validate_discount(discount.id, [1, 2], test_store.id)