"""
Unit tests for receipt generator utilities.
"""
import pytest
import random
from decimal import Decimal
from datetime import datetime
from utils.receipt_generator import (
    generate_receipt_html,
    generate_receipt_pdf,
    get_thermal_page_size
)
from domain.models.order import Order, OrderItem
from domain.models.payment import Payment
from sqlalchemy.orm import joinedload


@pytest.fixture
def test_order_with_items(db_session, test_store):
    """Create a test order."""
    # Generate unique order number to avoid duplicate key violations
    order_number = f"ORD{random.randint(100000, 999999)}"
    order = Order(
        store_id=test_store.id,
        order_number=order_number,
        source="cashier",
        order_type="dine_in",
        status="Paid",
        subtotal_amount=Decimal("50.00"),
        discount_amount=Decimal("5.00"),
        tax_amount=Decimal("4.50"),
        total_amount=Decimal("49.50")
    )
    db_session.add(order)
    db_session.commit()
    db_session.refresh(order)
    
    # Add order item
    item = OrderItem(
        store_id=test_store.id,
        order_id=order.id,
        product_id=1,
        product_name_snapshot="Test Product",
        quantity=2,
        unit_price=Decimal("25.00"),
        line_subtotal=Decimal("50.00"),
        line_discount=Decimal("0.00"),
        line_tax=Decimal("4.50"),
        line_total=Decimal("54.50")
    )
    db_session.add(item)
    db_session.commit()
    
    # Add payment
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        method="cash",
        amount=Decimal("49.50"),
        currency="USD",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    
    # Refresh order to load relationships
    db_session.refresh(order)
    # Eager load relationships using actual relationship attributes
    order = db_session.query(Order).options(
        joinedload(Order.store),
        joinedload(Order.items),
        joinedload(Order.payments),
        joinedload(Order.table)
    ).filter_by(id=order.id).first()
    
    return order


def test_generate_receipt_html(test_order_with_items):
    """Test generating receipt HTML."""
    html = generate_receipt_html(test_order_with_items, language="en")
    
    assert isinstance(html, str)
    assert "Test Store" in html
    assert test_order_with_items.order_number in html
    assert "Test Product" in html
    assert "50.00" in html or "50" in html
    assert "49.50" in html or "49" in html


def test_generate_receipt_html_with_table(test_order_with_items, db_session):
    """Test generating receipt HTML with table."""
    from domain.models.dining_table import DiningTable
    
    table = DiningTable(
        store_id=test_order_with_items.store_id,
        name_or_number="Table 5",
        capacity=4,
        is_active=True
    )
    db_session.add(table)
    db_session.commit()
    db_session.refresh(table)
    
    test_order_with_items.table_id = table.id
    db_session.commit()
    db_session.refresh(test_order_with_items)
    
    html = generate_receipt_html(test_order_with_items)
    assert "Table 5" in html or "Table" in html


def test_generate_receipt_pdf(test_order_with_items, monkeypatch):
    """Test generating receipt PDF."""
    # Set test environment to avoid weasyprint requirement
    monkeypatch.setenv("ENVIRONMENT", "test")
    
    pdf = generate_receipt_pdf(test_order_with_items, language="en")
    
    assert isinstance(pdf, bytes)
    assert len(pdf) > 0
    # In test mode, should return minimal PDF structure
    assert b"PDF" in pdf or b"%PDF" in pdf


def test_generate_receipt_pdf_thermal(test_order_with_items, monkeypatch):
    """Test generating receipt PDF for thermal printer."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    
    pdf = generate_receipt_pdf(
        test_order_with_items,
        language="en",
        format_type="thermal",
        printer_width=58
    )
    
    assert isinstance(pdf, bytes)
    assert len(pdf) > 0


def test_get_thermal_page_size():
    """Test getting thermal page size."""
    size = get_thermal_page_size(58)
    assert isinstance(size, tuple)
    assert len(size) == 2
    assert size[0] > 0
    assert size[1] == 1000
    
    size = get_thermal_page_size(80)
    assert size[0] > 0
    
    size = get_thermal_page_size(112)
    assert size[0] > 0

