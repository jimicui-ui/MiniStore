"""
API tests for payment endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_product
from domain.models.order import Order
from decimal import Decimal


@pytest.mark.api
class TestPaymentEndpoints:
    """Test payment API endpoints."""
    
    async def test_create_payment(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_product):
        """Test creating a payment."""
        # Create an order first
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-001",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("55.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={
                "method": "cash",
                "amount": 55.00,
                "currency": "USD"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
        assert data["data"]["status"] == "paid"
        assert data["data"]["method"] == "cash"
    
    async def test_get_payment_history(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test getting payment history for an order."""
        # Create order and payment
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-002",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Create payment via API
        await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={
                "method": "cash",
                "amount": 50.00
            }
        )
        
        # Get payment history
        response = await async_client.get(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
        assert len(data["data"]) >= 1
    
    async def test_process_refund(self, async_client: AsyncClient, cashier_headers, db_session, test_store, test_admin_user):
        """Test processing a refund."""
        # Create order and payment
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-003",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Create payment
        payment_response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={
                "method": "cash",
                "amount": 50.00
            }
        )
        payment_id = payment_response.json()["data"]["id"]
        
        # Process refund
        response = await async_client.post(
            f"/api/v1/payments/{payment_id}/refund",
            headers=cashier_headers,
            json={
                "amount": 50.00,
                "reason": "Customer request"
            }
        )
        
        assert response.status_code in [200, 201]
        data = response.json()
        assert "data" in data
        assert "refund" in data["data"]["status"].lower() or data["data"]["status"] in ["refunded-full", "refunded-partial"]
    
    async def test_process_refund_missing_reason(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test refund without reason fails."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-004",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        payment_response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={"method": "cash", "amount": 50.00}
        )
        payment_id = payment_response.json()["data"]["id"]
        
        response = await async_client.post(
            f"/api/v1/payments/{payment_id}/refund",
            headers=cashier_headers,
            json={"amount": 50.00}
            # Missing reason
        )
        
        assert response.status_code in [400, 422]
    
    async def test_process_partial_refund(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test processing a partial refund."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-005",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("100.00"),
            total_amount=Decimal("100.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Create payment
        payment_response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={"method": "cash", "amount": 100.00}
        )
        payment_id = payment_response.json()["data"]["id"]
        
        # Process partial refund
        response = await async_client.post(
            f"/api/v1/payments/{payment_id}/refund",
            headers=cashier_headers,
            json={
                "amount": 30.00,
                "reason": "Partial refund request"
            }
        )
        
        assert response.status_code in [200, 201]
        data = response.json()
        assert "data" in data
    
    async def test_process_refund_exceeds_amount(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test refund exceeding payment amount fails."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-006",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        payment_response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={"method": "cash", "amount": 50.00}
        )
        payment_id = payment_response.json()["data"]["id"]
        
        # Try to refund more than paid
        response = await async_client.post(
            f"/api/v1/payments/{payment_id}/refund",
            headers=cashier_headers,
            json={
                "amount": 100.00,  # More than payment
                "reason": "Test"
            }
        )
        
        assert response.status_code in [400, 422]
    
    async def test_void_payment(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test voiding a payment."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-007",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Create payment - it will be in "unpaid" status by default
        payment_response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={"method": "cash", "amount": 50.00}
        )
        payment_id = payment_response.json()["data"]["id"]
        
        # Note: Payment is created as "paid" by default when order status allows it
        # To test void, we need to create a payment that stays unpaid
        # Actually, void can only be done on unpaid payments, so we need to ensure
        # the payment is unpaid. Let's check the payment status first.
        get_payment_response = await async_client.get(
            f"/api/v1/payments/{payment_id}",
            headers=cashier_headers
        )
        payment_data = get_payment_response.json()["data"]
        
        # If payment is already paid, we can't void it - skip this test scenario
        # or create payment differently. Actually, void endpoint should handle this.
        # Let's just try to void and expect appropriate error if it's paid
        if payment_data["status"] != "unpaid":
            # Payment was auto-paid, void should fail with appropriate error
            response = await async_client.post(
                f"/api/v1/payments/{payment_id}/void",
                headers=cashier_headers,
                json={"reason": "Payment error"}
            )
            assert response.status_code == 400  # Should return 400 for business rule error
            return
        
        # Void payment (only if unpaid)
        response = await async_client.post(
            f"/api/v1/payments/{payment_id}/void",
            headers=cashier_headers,
            json={"reason": "Payment error"}
        )
        
        assert response.status_code in [200, 201]
        data = response.json()
        assert "data" in data
        assert data["data"]["status"] == "voided"
    
    async def test_void_payment_missing_reason(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test voiding payment without reason fails."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-008",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        payment_response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={"method": "cash", "amount": 50.00}
        )
        payment_id = payment_response.json()["data"]["id"]
        
        response = await async_client.post(
            f"/api/v1/payments/{payment_id}/void",
            headers=cashier_headers,
            json={}  # Missing reason
        )
        
        assert response.status_code in [400, 422]
    
    async def test_get_payment_details(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test getting payment details."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-009",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        payment_response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={"method": "cash", "amount": 50.00}
        )
        payment_id = payment_response.json()["data"]["id"]
        
        # Get payment details
        response = await async_client.get(
            f"/api/v1/payments/{payment_id}",
            headers=cashier_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or "id" in data
    
    async def test_get_payment_not_found(self, async_client: AsyncClient, cashier_headers):
        """Test getting non-existent payment."""
        response = await async_client.get(
            "/api/v1/payments/99999",
            headers=cashier_headers
        )
        
        assert response.status_code == 404
    
    async def test_list_payments(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test listing payments with filters."""
        # List all payments
        response = await async_client.get(
            f"/api/v1/payments?store_id={test_store.id}",
            headers=cashier_headers
        )
        assert response.status_code == 200
        
        # Filter by status
        response = await async_client.get(
            f"/api/v1/payments?store_id={test_store.id}&status=paid",
            headers=cashier_headers
        )
        assert response.status_code == 200
    
    async def test_create_payment_direct(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test creating payment via direct endpoint (lines 28-37)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-DIRECT",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        response = await async_client.post(
            "/api/v1/payments/",
            headers=cashier_headers,
            json={
                "order_id": order.id,
                "method": "cash",
                "amount": 50.00,
                "currency": "USD"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "data" in data
        assert data["data"]["status"] == "paid"
    
    async def test_update_payment(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test updating payment."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-010",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        payment_response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={"method": "cash", "amount": 50.00}
        )
        payment_id = payment_response.json()["data"]["id"]
        
        # Update payment
        response = await async_client.put(
            f"/api/v1/payments/{payment_id}",
            headers=cashier_headers,
            json={"reference": "REF-12345"}
        )
        
        assert response.status_code in [200, 204]
    
    async def test_update_payment_invalid_status(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test updating payment with status change fails (line 110)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-STATUS",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        payment_response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={"method": "cash", "amount": 50.00}
        )
        payment_id = payment_response.json()["data"]["id"]
        
        # Try to update status directly (should fail)
        response = await async_client.put(
            f"/api/v1/payments/{payment_id}",
            headers=cashier_headers,
            json={"status": "voided"}
        )
        
        assert response.status_code in [400, 422]
    
    async def test_update_payment_validation_error(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test updating payment with invalid data (lines 86-95)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-VALID",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        payment_response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            headers=cashier_headers,
            json={"method": "cash", "amount": 50.00}
        )
        payment_id = payment_response.json()["data"]["id"]
        
        # Try to update with invalid status value
        response = await async_client.put(
            f"/api/v1/payments/{payment_id}",
            headers=cashier_headers,
            json={"status": "invalid_status_value"}
        )
        
        assert response.status_code == 422
    
    async def test_void_payment_success(self, async_client: AsyncClient, cashier_headers, db_session, test_store):
        """Test voiding payment successfully (lines 151-152)."""
        from domain.models.payment import Payment
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-VOID-SUCCESS",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Create unpaid payment directly
        payment = Payment(
            store_id=test_store.id,
            order_id=order.id,
            status="unpaid",
            method="cash",
            amount=Decimal("50.00")
        )
        db_session.add(payment)
        db_session.commit()
        db_session.refresh(payment)
        
        # Void the payment
        response = await async_client.post(
            f"/api/v1/payments/{payment.id}/void",
            headers=cashier_headers,
            json={"reason": "Customer cancelled"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert data["data"]["status"] == "voided"
    
    async def test_create_payment_unauthorized(self, async_client: AsyncClient, db_session, test_store):
        """Test creating payment without authentication."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-011",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        response = await async_client.post(
            f"/api/v1/orders/{order.id}/payments",
            json={"method": "cash", "amount": 50.00}
        )
        
        assert response.status_code == 401