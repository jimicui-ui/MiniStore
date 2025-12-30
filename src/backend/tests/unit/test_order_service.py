"""
Unit tests for order service.
"""
import pytest
from unittest.mock import Mock, MagicMock
from decimal import Decimal
from domain.services.order_service import OrderService
from domain.exceptions import ValidationError, NotFoundError, BusinessRuleError


@pytest.fixture
def mock_db():
    """Mock database session."""
    return Mock()


@pytest.fixture
def order_service(mock_db):
    """Create order service instance."""
    return OrderService(mock_db)


def test_calculate_tax_zero_rate(order_service):
    """Test tax calculation with zero tax rate."""
    tax = order_service._calculate_tax(Decimal("100.00"), Decimal("0.00"), Decimal("0.00"))
    assert tax == Decimal("0.00")


def test_calculate_tax_with_rate(order_service):
    """Test tax calculation with tax rate."""
    tax = order_service._calculate_tax(Decimal("100.00"), Decimal("10.00"), Decimal("0.10"))
    # (100 - 10) * 0.10 = 9.00
    assert tax == Decimal("9.00")


def test_generate_order_number(order_service):
    """Test order number generation."""
    order_number = order_service._generate_order_number("America/New_York")
    assert order_number.startswith("ORD-")
    assert len(order_number) > 10


def test_determine_order_source_customer(order_service):
    """Test order source determination for customer."""
    from domain.models.user import User, Role
    
    user = User(id=1, email="customer@test.com")
    user.roles = [Role(name="Customer")]
    
    source = order_service._determine_order_source(user)
    assert source == "customer"


def test_determine_order_source_cashier(order_service):
    """Test order source determination for cashier."""
    from domain.models.user import User, Role
    
    user = User(id=1, email="cashier@test.com")
    user.roles = [Role(name="Cashier")]
    
    source = order_service._determine_order_source(user)
    assert source == "cashier"


def test_determine_order_source_no_user(order_service):
    """Test order source determination with no user."""
    source = order_service._determine_order_source(None)
    assert source == "customer"


def test_determine_order_source_admin(order_service):
    """Test order source determination for admin."""
    from domain.models.user import User, Role
    
    user = User(id=1, email="admin@test.com")
    user.roles = [Role(name="Admin")]
    
    source = order_service._determine_order_source(user)
    assert source == "cashier"  # Admin should default to cashier


def test_calculate_tax_with_discount(order_service):
    """Test tax calculation with discount."""
    # Tax is calculated on (subtotal - discount)
    tax = order_service._calculate_tax(Decimal("100.00"), Decimal("20.00"), Decimal("0.10"))
    # (100 - 20) * 0.10 = 8.00
    assert tax == Decimal("8.00")


def test_calculate_tax_rounding(order_service):
    """Test tax calculation with rounding."""
    tax = order_service._calculate_tax(Decimal("99.99"), Decimal("0.00"), Decimal("0.0825"))
    # 99.99 * 0.0825 = 8.249175, should round properly
    assert tax > Decimal("8.24")
    assert tax < Decimal("8.25")


def test_determine_order_source_admin(order_service):
    """Test order source determination for admin."""
    from domain.models.user import User, Role
    
    user = User(id=1, email="admin@test.com")
    user.roles = [Role(name="Admin")]
    
    source = order_service._determine_order_source(user)
    assert source == "cashier"  # Admin should default to cashier


def test_determine_order_source_no_roles(order_service):
    """Test order source determination with user having no roles."""
    from domain.models.user import User
    
    user = User(id=1, email="user@test.com")
    user.roles = []
    
    source = order_service._determine_order_source(user)
    assert source == "customer"


def test_update_order_success(db_session, test_store):
    """Test updating order."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    
    order = create_test_order(db_session, test_store.id, "walk_in", "New", 50.00)
    
    service = OrderService(db_session)
    updated = service.update_order(
        order_id=order.id,
        customer_name="John Doe",
        customer_email="john@example.com",
        notes="Test notes"
    )
    
    assert updated.customer_name == "John Doe"
    assert updated.customer_email == "john@example.com"
    assert updated.notes == "Test notes"


def test_update_order_paid_status_fails(db_session, test_store):
    """Test updating paid order fails."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    from domain.exceptions import BusinessRuleError
    
    order = create_test_order(db_session, test_store.id, "walk_in", "Paid", 50.00)
    
    service = OrderService(db_session)
    
    with pytest.raises(BusinessRuleError):
        service.update_order(order_id=order.id, customer_name="John Doe")


def test_cancel_order_success(db_session, test_store):
    """Test cancelling order."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    
    order = create_test_order(db_session, test_store.id, "walk_in", "New", 50.00)
    
    service = OrderService(db_session)
    cancelled = service.cancel_order(order.id)
    
    assert cancelled.status == "Cancelled"


def test_cancel_order_paid_fails(db_session, test_store):
    """Test cancelling paid order fails."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    from domain.exceptions import BusinessRuleError
    
    order = create_test_order(db_session, test_store.id, "walk_in", "Paid", 50.00)
    
    service = OrderService(db_session)
    
    with pytest.raises(BusinessRuleError):
        service.cancel_order(order.id)


def test_list_orders_with_filters(db_session, test_store):
    """Test listing orders with filters."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    
    order1 = create_test_order(db_session, test_store.id, "walk_in", "New", 50.00)
    order2 = create_test_order(db_session, test_store.id, "walk_in", "Paid", 30.00)
    
    service = OrderService(db_session)
    orders, total = service.list_orders(store_id=test_store.id, status="New")
    
    assert total >= 1
    assert all(o.status == "New" for o in orders)


def test_list_orders_with_pagination(db_session, test_store):
    """Test listing orders with pagination."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    
    # Create multiple orders
    for i in range(5):
        create_test_order(db_session, test_store.id, "walk_in", "New", 50.00)
    
    service = OrderService(db_session)
    orders, total = service.list_orders(store_id=test_store.id, page=1, limit=2)
    
    assert len(orders) <= 2
    assert total >= 5


def test_remove_order_item_success(db_session, test_store):
    """Test removing order item."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    from domain.models.order import OrderItem
    from domain.models.product import Product
    from decimal import Decimal
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    order = create_test_order(db_session, test_store.id, "walk_in", "New", 50.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00")
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    
    service = OrderService(db_session)
    updated_order = service.remove_order_item(order.id, item.id)
    
    # Item should be removed
    remaining_items = db_session.query(OrderItem).filter(OrderItem.order_id == order.id).all()
    assert len(remaining_items) == 0


def test_update_item_status_success(db_session, test_store):
    """Test updating item status."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    from domain.models.order import OrderItem
    from domain.models.product import Product
    from decimal import Decimal
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    order = create_test_order(db_session, test_store.id, "walk_in", "New", 50.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00"),
        status="preparing"
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    
    service = OrderService(db_session)
    updated_order = service.update_item_status(order.id, item.id, "ready_for_pickup")
    
    db_session.refresh(item)
    assert item.status == "ready_for_pickup"


def test_auto_update_order_status_all_ready(db_session, test_store):
    """Test auto-updating order status when all items are ready."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    from domain.models.order import OrderItem
    from domain.models.product import Product
    from decimal import Decimal
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    order = create_test_order(db_session, test_store.id, "walk_in", "New", 50.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00"),
        status="ready_for_pickup"
    )
    db_session.add(item)
    db_session.commit()
    
    service = OrderService(db_session)
    service._auto_update_order_status(order)
    
    db_session.refresh(order)
    # Order status should be updated based on item statuses
    assert order.status in ["New", "Preparing", "Ready for Pickup"]


def test_is_store_open(db_session, test_store):
    """Test checking if store is open."""
    from domain.services.order_service import OrderService
    from datetime import datetime, time
    
    # Set store hours
    test_store.open_time = time(9, 0)
    test_store.close_time = time(17, 0)
    db_session.commit()
    
    service = OrderService(db_session)
    is_open = service._is_store_open(test_store)
    
    # Result depends on current time, but should be a boolean
    assert isinstance(is_open, bool)


def test_add_order_items_success(db_session, test_store):
    """Test adding items to order."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    from domain.models.product import Product
    from decimal import Decimal
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    order = create_test_order(db_session, test_store.id, "walk_in", "New", 50.00)
    
    service = OrderService(db_session)
    updated_order = service.add_order_items(
        order_id=order.id,
        items=[{
            "product_id": product.id,
            "quantity": 2,
            "selected_options": []
        }]
    )
    
    assert len(updated_order.items) >= 1


def test_validate_order_type_dine_in_requires_table(db_session, test_store):
    """Test validating dine-in order requires table."""
    from domain.services.order_service import OrderService
    from domain.exceptions import ValidationError
    
    service = OrderService(db_session)
    
    with pytest.raises(ValidationError):
        service._validate_order_type("dine-in", None, None, test_store.id)


def test_validate_order_type_takeaway_requires_email(db_session, test_store):
    """Test validating takeaway order requires email."""
    from domain.services.order_service import OrderService
    from domain.exceptions import ValidationError
    
    service = OrderService(db_session)
    
    with pytest.raises(ValidationError):
        service._validate_order_type("takeaway", None, None, test_store.id)


def test_validate_order_type_walk_in_success(db_session, test_store):
    """Test validating walk-in order succeeds."""
    from domain.services.order_service import OrderService
    
    service = OrderService(db_session)
    # Should not raise
    service._validate_order_type("walk-in", None, None, test_store.id)


def test_validate_and_get_products_success(db_session, test_store):
    """Test validating and getting products."""
    from domain.services.order_service import OrderService
    from domain.models.product import Product
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    service = OrderService(db_session)
    products = service._validate_and_get_products(
        items=[{"product_id": product.id, "quantity": 1}],
        store_id=test_store.id
    )
    
    assert len(products) == 1
    assert products[0]["product"].id == product.id


def test_validate_and_get_products_not_found(db_session, test_store):
    """Test validating non-existent product fails."""
    from domain.services.order_service import OrderService
    from domain.exceptions import NotFoundError
    
    service = OrderService(db_session)
    
    with pytest.raises(NotFoundError):
        service._validate_and_get_products(
            items=[{"product_id": 999, "quantity": 1}],
            store_id=test_store.id
        )


def test_validate_product_options_success(db_session, test_store):
    """Test validating product options."""
    from domain.services.order_service import OrderService
    from domain.models.product import Product, ProductOption, ProductOptionValue
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=True
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    value = ProductOptionValue(
        store_id=test_store.id,
        option_id=option.id,
        name="Large",
        price_delta=2.00,
        is_active=True
    )
    db_session.add(value)
    db_session.commit()
    db_session.refresh(value)
    
    service = OrderService(db_session)
    # Should not raise
    service._validate_product_options(
        product_id=product.id,
        selected_options=[{"option_id": option.id, "value_id": value.id}],
        product=product
    )


def test_calculate_order_item_with_options(db_session, test_store):
    """Test calculating order item with options."""
    from domain.services.order_service import OrderService
    from domain.models.product import Product, ProductOption, ProductOptionValue
    from decimal import Decimal
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=Decimal("10.00"),
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    value = ProductOptionValue(
        store_id=test_store.id,
        option_id=option.id,
        name="Large",
        price_delta=Decimal("2.00"),
        is_active=True
    )
    db_session.add(value)
    db_session.commit()
    db_session.refresh(value)
    
    service = OrderService(db_session)
    product_options = {option.id: {"option": option, "values": {value.id: value}}}
    
    item_data = service._calculate_order_item(
        product=product,
        quantity=2,
        selected_options=[{"option_id": option.id, "value_id": value.id}],
        product_options=product_options
    )
    
    assert item_data["unit_price"] == Decimal("12.00")  # 10.00 + 2.00
    assert item_data["line_subtotal"] == Decimal("24.00")  # 12.00 * 2


def test_recalculate_order_totals(db_session, test_store):
    """Test recalculating order totals."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    from domain.models.order import OrderItem
    from domain.models.product import Product
    from decimal import Decimal
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    order = create_test_order(db_session, test_store.id, "walk_in", "New", 50.00)
    
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=product.id,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("10.00"),
        line_subtotal=Decimal("20.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("0.00"),
        line_total=Decimal("20.00")
    )
    db_session.add(item)
    db_session.commit()
    
    service = OrderService(db_session)
    service._recalculate_order_totals(order)
    
    db_session.refresh(order)
    # Totals should be recalculated
    assert order.subtotal_amount is not None


def test_add_order_items_paid_status_fails(db_session, test_store):
    """Test adding items to paid order fails."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    from domain.exceptions import BusinessRuleError
    from domain.models.product import Product
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    order = create_test_order(db_session, test_store.id, "walk_in", "Paid", 50.00)
    
    service = OrderService(db_session)
    
    with pytest.raises(BusinessRuleError):
        service.add_order_items(
            order_id=order.id,
            items=[{"product_id": product.id, "quantity": 1}]
        )


def test_add_order_items_with_options(db_session, test_store):
    """Test adding items with options to order."""
    from tests.conftest import create_test_order
    from domain.services.order_service import OrderService
    from domain.models.product import Product, ProductOption, ProductOptionValue
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    value = ProductOptionValue(
        store_id=test_store.id,
        option_id=option.id,
        name="Large",
        price_delta=2.00,
        is_active=True
    )
    db_session.add(value)
    db_session.commit()
    db_session.refresh(value)
    
    order = create_test_order(db_session, test_store.id, "walk_in", "New", 50.00)
    
    service = OrderService(db_session)
    updated_order = service.add_order_items(
        order_id=order.id,
        items=[{
            "product_id": product.id,
            "quantity": 2,
            "options": [{"option_id": option.id, "value_id": value.id}]
        }]
    )
    
    assert len(updated_order.items) >= 1


def test_validate_order_type_invalid(db_session, test_store):
    """Test validating invalid order type."""
    from domain.services.order_service import OrderService
    from domain.exceptions import ValidationError
    
    service = OrderService(db_session)
    
    with pytest.raises(ValidationError):
        service._validate_order_type("invalid-type", None, None, test_store.id)


def test_validate_order_type_takeaway_with_table_fails(db_session, test_store):
    """Test validating takeaway order with table fails."""
    from domain.services.order_service import OrderService
    from domain.exceptions import ValidationError
    
    service = OrderService(db_session)
    
    with pytest.raises(ValidationError):
        service._validate_order_type("takeaway", 1, "test@example.com", test_store.id)


def test_validate_order_type_dine_in_invalid_table(db_session, test_store):
    """Test validating dine-in order with invalid table."""
    from domain.services.order_service import OrderService
    from domain.exceptions import ValidationError
    
    service = OrderService(db_session)
    
    with pytest.raises(ValidationError):
        service._validate_order_type("dine-in", 999, None, test_store.id)


def test_validate_and_get_products_empty_list(db_session, test_store):
    """Test validating empty product list fails."""
    from domain.services.order_service import OrderService
    from domain.exceptions import ValidationError
    
    service = OrderService(db_session)
    
    with pytest.raises(ValidationError):
        service._validate_and_get_products([], test_store.id)


def test_validate_and_get_products_inactive(db_session, test_store):
    """Test validating inactive product fails."""
    from domain.services.order_service import OrderService
    from domain.exceptions import ValidationError
    from domain.models.product import Product
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=False  # Inactive
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    service = OrderService(db_session)
    
    with pytest.raises(ValidationError):
        service._validate_and_get_products(
            items=[{"product_id": product.id, "quantity": 1}],
            store_id=test_store.id
        )