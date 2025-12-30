"""
Unit tests for payment service.
"""
import pytest
from unittest.mock import Mock, MagicMock
from decimal import Decimal
from domain.services.payment_service import PaymentService
from domain.exceptions import NotFoundError, ValidationError


@pytest.fixture
def mock_db():
    """Mock database session."""
    return Mock()


@pytest.fixture
def payment_service(mock_db):
    """Create payment service instance."""
    return PaymentService(mock_db)


def test_create_payment_success(payment_service, mock_db):
    """Test successful payment creation."""
    from domain.models.order import Order
    from domain.models.payment import Payment
    
    mock_order = Order(
        id=1,
        store_id=1,
        total_amount=Decimal("100.00"),
        status="Pending for Bill"
    )
    
    # Mock order query
    mock_order_query = MagicMock()
    mock_order_query.filter.return_value.first.return_value = mock_order
    mock_db.query.return_value = mock_order_query
    
    # Mock payment creation
    def side_effect(model):
        if isinstance(model, Payment):
            model.id = 1
            return model
    
    mock_db.add.side_effect = side_effect
    
    payment = payment_service.create_payment(
        order_id=1,
        method="cash",
        amount=Decimal("100.00"),
        currency="USD"
    )
    
    assert payment is not None
    assert payment.method == "cash"
    assert payment.amount == Decimal("100.00")


def test_create_payment_order_not_found(payment_service, mock_db):
    """Test payment creation with non-existent order."""
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = None
    mock_db.query.return_value = mock_query
    
    with pytest.raises(NotFoundError):
        payment_service.create_payment(
            order_id=999,
            method="cash",
            amount=Decimal("100.00"),
            currency="USD"
        )


def test_create_payment_amount_mismatch(payment_service, mock_db):
    """Test payment creation with amount mismatch."""
    from domain.models.order import Order
    
    mock_order = Order(
        id=1,
        store_id=1,
        total_amount=Decimal("100.00"),
        status="Pending for Bill"
    )
    
    mock_query = MagicMock()
    mock_query.filter.return_value.first.return_value = mock_order
    mock_db.query.return_value = mock_query
    
    # Should allow partial payments, but test validation
    payment = payment_service.create_payment(
        order_id=1,
        method="cash",
        amount=Decimal("50.00"),
        currency="USD"
    )
    
    # Partial payments are allowed
    assert payment.amount == Decimal("50.00")

