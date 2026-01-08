"""
API tests for receipt endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_product
from domain.models.order import Order
from decimal import Decimal


@pytest.mark.api
class TestReceiptEndpoints:
    """Test receipt API endpoints."""
    
    async def test_get_receipt_text(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test generating text receipt for receipt printer."""
        # Create an order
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
        db_session.commit()
        db_session.refresh(order)
        
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt?format=text",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        assert "text/plain" in response.headers.get("content-type", "")
        assert len(response.content) > 0
        # Check receipt contains order number
        assert order.order_number in response.text
    
    async def test_get_receipt_text_with_printer_width(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test generating text receipt with specific printer width."""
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
        
        # Test with 58mm printer (48 characters wide)
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt?format=text&printer_width=58",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        assert "text/plain" in response.headers.get("content-type", "")
        
        # Test with 80mm printer (64 characters wide)
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt?format=text&printer_width=80",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        
        # Test with 112mm printer (80 characters wide)
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt?format=text&printer_width=112",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
    
    async def test_get_receipt_html(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test generating HTML receipt for web display."""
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
        
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt?format=html",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
        assert len(response.content) > 0
    
    async def test_get_receipt_default_format(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test that default format is text."""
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
        
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        # Default should be text format
        assert "text/plain" in response.headers.get("content-type", "")
    
    async def test_get_receipt_order_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test getting receipt for non-existent order."""
        response = await async_client.get(
            "/api/v1/orders/99999/receipt",
            headers=cashier_headers
        )
        
        assert response.status_code == 404
    
    async def test_get_receipt_order_with_store_not_found(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test getting receipt when order_with_store query returns None (line 40).
        
        Note: This tests defensive code that's difficult to reach in normal operation.
        Line 40 is a safety check in case the query on line 38 returns None even though
        service.get_order succeeded. This is tested by mocking OrderService.get_order
        to return an order, then patching the db.query to return None.
        """
        from unittest.mock import patch, MagicMock
        from domain.models.order import Order
        from decimal import Decimal
        
        # Create a real order first
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-999",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Mock OrderService.get_order to return the order (so it doesn't raise NotFoundError)
        # Then patch the db.query call specifically for Order model to return None
        with patch('api.routes.receipts.OrderService') as mock_service_class:
            mock_service = mock_service_class.return_value
            mock_service.get_order.return_value = order
            
            # Patch the db.query method on the session object passed to the route
            # We need to patch it at the point where it's called in the route
            original_query = db_session.query
            
            # Create a mock query chain that returns None for Order queries
            mock_query_chain = MagicMock()
            mock_query_chain.options.return_value.filter.return_value.first.return_value = None
            
            def mock_query(model):
                from domain.models.order import Order as OrderModel
                if model == OrderModel:
                    return mock_query_chain
                # For other models, use the original query method
                return original_query(model)
            
            # Temporarily replace the query method
            db_session.query = mock_query
            
            try:
                response = await async_client.get(
                    f"/api/v1/orders/{order.id}/receipt",
                    headers=cashier_headers
                )
                
                # This should hit line 40
                assert response.status_code == 404
                assert "Order not found" in response.json().get("detail", "")
            finally:
                # Restore original query method
                db_session.query = original_query
    
    async def test_get_receipt_with_language_parameter(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test generating receipt with language parameter (en, fr, zh)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-LANG-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Test with English
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt?language=en",
            headers=cashier_headers
        )
        assert response.status_code == 200
        assert "text/plain" in response.headers.get("content-type", "")
        
        # Test with French
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt?language=fr",
            headers=cashier_headers
        )
        assert response.status_code == 200
        
        # Test with Chinese
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt?language=zh",
            headers=cashier_headers
        )
        assert response.status_code == 200
    
    async def test_get_receipt_without_language_uses_default(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test that receipt without language parameter uses default language."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-DEFAULT-LANG-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Request without language parameter (should default to "en")
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        assert "text/plain" in response.headers.get("content-type", "")
        # Receipt should be generated successfully with default language
        assert len(response.text) > 0
    
    async def test_get_receipt_includes_all_required_fields(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test that receipt includes all required fields: store info, order details, items, totals, payments."""
        from domain.models.order import OrderItem
        from domain.models.payment import Payment
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-COMPLETE-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("100.00"),
            discount_amount=Decimal("10.00"),
            tax_amount=Decimal("9.00"),
            total_amount=Decimal("99.00"),
            customer_name="John Doe"
        )
        db_session.add(order)
        db_session.flush()
        
        # Add order item
        item = OrderItem(
            store_id=test_store.id,
            order_id=order.id,
            product_id=test_product.id,
            product_name_snapshot="Test Product",
            unit_price=Decimal("50.00"),
            quantity=2,
            line_subtotal=Decimal("100.00"),
            line_total=Decimal("100.00")
        )
        db_session.add(item)
        db_session.flush()
        
        # Add payment
        payment = Payment(
            store_id=test_store.id,
            order_id=order.id,
            status="paid",
            method="cash",
            amount=Decimal("99.00")
        )
        db_session.add(payment)
        db_session.commit()
        db_session.refresh(order)
        
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt?format=text",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        receipt_text = response.text
        
        # Check store info
        assert test_store.name in receipt_text
        if test_store.address:
            assert test_store.address in receipt_text or test_store.address[:20] in receipt_text
        
        # Check order details
        assert order.order_number in receipt_text
        assert "Order #:" in receipt_text
        assert "Date:" in receipt_text
        assert "Customer:" in receipt_text
        assert "John Doe" in receipt_text
        
        # Check items
        assert "Test Product" in receipt_text
        assert "x2" in receipt_text or "x 2" in receipt_text
        
        # Check totals
        assert "Subtotal:" in receipt_text
        assert "Discount:" in receipt_text
        assert "Tax:" in receipt_text
        assert "TOTAL:" in receipt_text
        assert "$99.00" in receipt_text or "99.00" in receipt_text
        
        # Check payment
        assert "Payment" in receipt_text
        assert "Cash" in receipt_text or "cash" in receipt_text
    
    async def test_get_receipt_uses_store_printer_width(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test that receipt uses store's receipt_printer_width setting when printer_width not specified."""
        # Set store's receipt printer width to 58mm
        test_store.receipt_printer_width = 58
        db_session.commit()
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-STORE-WIDTH-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Request without printer_width parameter (should use store's setting)
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/receipt?format=text",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        # Receipt should be formatted for 58mm width (48 characters)
        lines = response.text.split('\n')
        for line in lines:
            # Allow some tolerance for formatting
            assert len(line) <= 50, f"Line too long for 58mm printer: {len(line)} chars"
