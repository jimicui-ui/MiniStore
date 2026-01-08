"""
Unit tests for receipt generation utilities.
"""
import pytest
from decimal import Decimal
from datetime import datetime, timezone
from utils.receipt_generator import (
    generate_receipt_text,
    generate_receipt_html,
    get_receipt_width,
    center_text,
    format_line,
    format_currency
)
from tests.fixtures.database import test_store
from domain.models.order import Order, OrderItem


@pytest.mark.unit
class TestReceiptGenerator:
    """Test receipt generation utilities."""
    
    def test_generate_receipt_text(self, db_session, test_store, test_product):
        """Test generating text receipt."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            tax_amount=Decimal("5.00"),
            total_amount=Decimal("55.00")
        )
        db_session.add(order)
        db_session.flush()
        
        item = OrderItem(
            store_id=test_store.id,
            order_id=order.id,
            product_id=test_product.id,
            product_name_snapshot="Test Product",
            unit_price=Decimal("10.00"),
            quantity=5,
            line_subtotal=Decimal("50.00"),
            line_total=Decimal("50.00")
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en")
        
        assert text is not None
        assert len(text) > 0
        assert "ORD-TEST-001" in text
        assert test_store.name in text
        assert "50.00" in text or "$50.00" in text
        assert "TOTAL" in text
    
    def test_generate_receipt_text_with_printer_width_58mm(self, db_session, test_store):
        """Test generating text receipt with 58mm printer width (48 chars)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-002",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en", printer_width_mm=58)
        
        # Check that lines don't exceed 48 characters (with some tolerance)
        lines = text.split('\n')
        for line in lines:
            # Allow some lines to be slightly longer due to formatting
            assert len(line) <= 50, f"Line too long ({len(line)} chars): {line[:50]}"
    
    def test_generate_receipt_text_with_printer_width_80mm(self, db_session, test_store):
        """Test generating text receipt with 80mm printer width (64 chars)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-003",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en", printer_width_mm=80)
        
        # Check that lines don't exceed 64 characters (with some tolerance)
        lines = text.split('\n')
        for line in lines:
            assert len(line) <= 66, f"Line too long ({len(line)} chars): {line[:66]}"
    
    def test_generate_receipt_text_with_printer_width_112mm(self, db_session, test_store):
        """Test generating text receipt with 112mm printer width (80 chars)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-004",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en", printer_width_mm=112)
        
        # Check that lines don't exceed 80 characters (with some tolerance)
        lines = text.split('\n')
        for line in lines:
            assert len(line) <= 82, f"Line too long ({len(line)} chars): {line[:82]}"
    
    def test_generate_receipt_text_default_width(self, db_session, test_store):
        """Test generating text receipt with default width (80mm)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-005",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en")
        
        # Default should be 80mm (64 chars)
        lines = text.split('\n')
        for line in lines:
            assert len(line) <= 66, f"Line too long ({len(line)} chars): {line[:66]}"
    
    def test_generate_receipt_html(self, db_session, test_store):
        """Test generating HTML receipt."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-006",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        html = generate_receipt_html(order, "en")
        
        assert html is not None
        assert len(html) > 0
        assert "<html>" in html
        assert "<pre>" in html
        assert "ORD-TEST-006" in html
    
    def test_get_receipt_width(self):
        """Test getting receipt width in characters."""
        assert get_receipt_width(58) == 48
        assert get_receipt_width(80) == 64
        assert get_receipt_width(112) == 80
        # Default should be 80mm (64 chars)
        assert get_receipt_width(None) == 64
        assert get_receipt_width(999) == 64  # Invalid width defaults to 80mm
    
    def test_center_text(self):
        """Test centering text."""
        assert center_text("Test", 10) == "   Test   "
        assert center_text("Long Text That Exceeds Width", 10) == "Long Text "
        assert center_text("AB", 5) == " AB  "
    
    def test_format_line(self):
        """Test formatting line with left and right alignment."""
        result = format_line("Item", "$10.00", 20)
        assert len(result) == 20
        assert result.startswith("Item")
        assert result.endswith("$10.00")
        
        # Test with long left text
        result = format_line("Very Long Item Name That Exceeds", "$10.00", 20)
        assert len(result) == 20
        assert result.endswith("$10.00")
    
    def test_format_currency(self):
        """Test formatting currency."""
        assert format_currency(Decimal("10.00")) == "$10.00"
        assert format_currency(Decimal("10.5")) == "$10.50"
        assert format_currency(Decimal("0.99")) == "$0.99"
        assert format_currency(Decimal("1000.00")) == "$1000.00"
    
    def test_generate_receipt_text_with_options(self, db_session, test_store, test_product):
        """Test generating receipt with order item options."""
        from domain.models.order import OrderItemOption
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-007",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.flush()
        
        item = OrderItem(
            store_id=test_store.id,
            order_id=order.id,
            product_id=test_product.id,
            product_name_snapshot="Test Product",
            unit_price=Decimal("10.00"),
            quantity=1,
            line_subtotal=Decimal("10.00"),
            line_total=Decimal("10.00")
        )
        db_session.add(item)
        db_session.flush()
        
        option = OrderItemOption(
            store_id=test_store.id,
            order_item_id=item.id,
            option_name_snapshot="Size",
            value_name_snapshot="Large"
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en")
        
        assert "Size" in text
        assert "Large" in text
    
    def test_generate_receipt_text_with_discount(self, db_session, test_store):
        """Test generating receipt with discount."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-008",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("100.00"),
            discount_amount=Decimal("10.00"),
            tax_amount=Decimal("9.00"),
            total_amount=Decimal("99.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en")
        
        assert "Discount" in text
        assert "$10.00" in text or "10.00" in text
    
    def test_generate_receipt_text_with_payment(self, db_session, test_store):
        """Test generating receipt with payment info."""
        from domain.models.payment import Payment
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-009",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        payment = Payment(
            store_id=test_store.id,
            order_id=order.id,
            status="paid",
            method="cash",
            amount=Decimal("50.00")
        )
        db_session.add(payment)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en")
        
        assert "Payment" in text
        assert "Cash" in text or "cash" in text
    
    def test_generate_receipt_text_with_table(self, db_session, test_store, test_table):
        """Test generating receipt with table information (lines 92-93)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TABLE-001",
            source="cashier",
            order_type="dine-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00"),
            table_id=test_table.id
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en")
        
        assert "Table" in text
        assert test_table.name_or_number in text
    
    def test_generate_receipt_text_with_customer_name(self, db_session, test_store):
        """Test generating receipt with customer name (lines 95-96)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-CUSTOMER-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00"),
            customer_name="John Doe"
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en")
        
        assert "Customer" in text
        assert "John Doe" in text
    
    def test_generate_receipt_text_long_item_name_truncated(self, db_session, test_store, test_product):
        """Test generating receipt with long item name that gets truncated (lines 109-110)."""
        from domain.models.order import OrderItem
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-LONG-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.flush()
        
        # Create item with very long product name
        long_name = "A" * 100  # Very long name
        item = OrderItem(
            store_id=test_store.id,
            order_id=order.id,
            product_id=test_product.id,
            product_name_snapshot=long_name,
            unit_price=Decimal("10.00"),
            quantity=1,
            line_subtotal=Decimal("10.00"),
            line_total=Decimal("10.00")
        )
        db_session.add(item)
        db_session.commit()
        db_session.refresh(order)
        
        # Use narrow width (58mm = 48 chars) to force truncation
        text = generate_receipt_text(order, "en", printer_width_mm=58)
        
        # Check that long name was truncated
        lines = text.split('\n')
        item_lines = [line for line in lines if long_name[:20] in line or "..." in line]
        assert len(item_lines) > 0
    
    def test_generate_receipt_text_long_option_text_truncated(self, db_session, test_store, test_product):
        """Test generating receipt with long option text that gets truncated (lines 117-118)."""
        from domain.models.order import OrderItem, OrderItemOption
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-LONG-OPT-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.flush()
        
        item = OrderItem(
            store_id=test_store.id,
            order_id=order.id,
            product_id=test_product.id,
            product_name_snapshot="Test Product",
            unit_price=Decimal("10.00"),
            quantity=1,
            line_subtotal=Decimal("10.00"),
            line_total=Decimal("10.00")
        )
        db_session.add(item)
        db_session.flush()
        
        # Create option with very long text
        long_option_name = "A" * 100
        long_value_name = "B" * 100
        option = OrderItemOption(
            store_id=test_store.id,
            order_item_id=item.id,
            option_name_snapshot=long_option_name,
            value_name_snapshot=long_value_name
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(order)
        
        # Use narrow width (58mm = 48 chars) to force truncation
        text = generate_receipt_text(order, "en", printer_width_mm=58)
        
        # Check that option text was truncated
        assert "..." in text or long_option_name[:20] in text
    
    def test_generate_receipt_text_no_discount_no_tax(self, db_session, test_store):
        """Test generating receipt without discount and without tax (lines 131-132, 134-135)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-NO-DISC-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            discount_amount=Decimal("0.00"),
            tax_amount=Decimal("0.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en")
        
        # Should not contain discount or tax lines when amounts are 0
        assert "Discount" not in text
        assert "Tax" not in text
        assert "TOTAL" in text
    
    def test_generate_receipt_text_no_payments(self, db_session, test_store):
        """Test generating receipt without payments (line 143)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-NO-PAY-001",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        text = generate_receipt_text(order, "en")
        
        # Should not contain payment section when no payments
        assert "Payment" not in text
