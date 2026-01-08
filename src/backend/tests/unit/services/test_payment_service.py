"""
Unit tests for payment service.
"""
import pytest
from decimal import Decimal
from domain.services.payment_service import PaymentService
from domain.exceptions import NotFoundError, ValidationError, BusinessRuleError
from tests.fixtures.database import test_store, test_admin_user
from domain.models.order import Order


@pytest.mark.unit
class TestPaymentService:
    """Test payment service."""
    
    def test_create_payment_success(self, db_session, test_store):
        """Test creating a payment."""
        # Create an order first
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-001",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            discount_amount=Decimal("0.00"),
            tax_amount=Decimal("5.00"),
            total_amount=Decimal("55.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        service = PaymentService(db_session)
        
        payment = service.create_payment(
            order_id=order.id,
            method="cash",
            amount=Decimal("55.00")
        )
        
        assert payment.id is not None
        assert payment.status == "paid"
        assert payment.method == "cash"
        assert payment.amount == Decimal("55.00")
        
        # Verify order status updated
        db_session.refresh(order)
        assert order.status == "Paid"
    
    def test_create_payment_order_not_found(self, db_session):
        """Test creating payment for non-existent order."""
        service = PaymentService(db_session)
        
        with pytest.raises(NotFoundError):
            service.create_payment(
                order_id=99999,
                method="cash",
                amount=Decimal("10.00")
            )
    
    def test_create_payment_negative_amount(self, db_session, test_store):
        """Test creating payment with negative amount."""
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
        
        service = PaymentService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.create_payment(
                order_id=order.id,
                method="cash",
                amount=Decimal("-10.00")
            )
        
        assert "greater than 0" in str(exc_info.value)
    
    def test_create_payment_invalid_method(self, db_session, test_store):
        """Test creating payment with invalid method."""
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
        
        service = PaymentService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.create_payment(
                order_id=order.id,
                method="invalid",
                amount=Decimal("50.00")
            )
        
        assert "Invalid payment method" in str(exc_info.value)
    
    def test_create_payment_already_paid(self, db_session, test_store):
        """Test creating payment for already paid order."""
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
        
        service = PaymentService(db_session)
        
        with pytest.raises(BusinessRuleError) as exc_info:
            service.create_payment(
                order_id=order.id,
                method="cash",
                amount=Decimal("50.00")
            )
        
        assert "already paid" in str(exc_info.value).lower()
    
    def test_get_payment_success(self, db_session, test_store):
        """Test getting payment by ID."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-005",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        
        retrieved = service.get_payment(payment.id)
        
        assert retrieved.id == payment.id
        assert retrieved.amount == payment.amount
    
    def test_get_payment_not_found(self, db_session):
        """Test getting non-existent payment."""
        service = PaymentService(db_session)
        
        with pytest.raises(NotFoundError):
            service.get_payment(99999)
    
    def test_list_payments(self, db_session, test_store):
        """Test listing payments."""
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
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        
        payments = service.list_payments(store_id=test_store.id)
        
        assert len(payments) >= 1
        assert any(p.id == payment.id for p in payments)
    
    def test_process_refund_full(self, db_session, test_store, test_admin_user):
        """Test processing full refund."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-007",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",  # Order must not be paid to create payment
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        # Update order status to Paid after payment
        order.status = "Paid"
        db_session.commit()
        
        refunded = service.process_refund(
            payment_id=payment.id,
            amount=Decimal("50.00"),
            reason="Customer request",
            user_id=test_admin_user.id
        )
        
        assert refunded.status in ["refunded-full", "refunded-partial"]
        assert refunded.refund_reason == "Customer request"
        assert refunded.refunded_by_user_id == test_admin_user.id
    
    def test_list_payments_with_order_id(self, db_session, test_store):
        """Test listing payments filtered by order_id."""
        order1 = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-008",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        order2 = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-009",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("30.00"),
            total_amount=Decimal("30.00")
        )
        db_session.add_all([order1, order2])
        db_session.commit()
        
        service = PaymentService(db_session)
        payment1 = service.create_payment(order1.id, "cash", Decimal("50.00"))
        payment2 = service.create_payment(order2.id, "card", Decimal("30.00"))
        
        payments = service.list_payments(order_id=order1.id)
        
        assert len(payments) >= 1
        assert all(p.order_id == order1.id for p in payments)
        assert any(p.id == payment1.id for p in payments)
    
    def test_list_payments_with_status(self, db_session, test_store):
        """Test listing payments filtered by status."""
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
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        
        paid_payments = service.list_payments(status="paid")
        
        assert len(paid_payments) >= 1
        assert all(p.status == "paid" for p in paid_payments)
    
    def test_process_refund_partial(self, db_session, test_store, test_admin_user):
        """Test processing partial refund."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-011",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("100.00"),
            total_amount=Decimal("100.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("100.00"))
        order.status = "Paid"
        db_session.commit()
        
        refunded = service.process_refund(
            payment_id=payment.id,
            amount=Decimal("30.00"),
            reason="Partial refund",
            user_id=test_admin_user.id
        )
        
        assert refunded.status == "refunded-partial"
        assert refunded.refund_reason == "Partial refund"
    
    def test_process_refund_amount_exceeds_payment(self, db_session, test_store, test_admin_user):
        """Test refund amount exceeding payment amount fails."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-012",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        order.status = "Paid"
        db_session.commit()
        
        with pytest.raises(ValidationError) as exc_info:
            service.process_refund(
                payment_id=payment.id,
                amount=Decimal("100.00"),  # More than payment amount
                reason="Test",
                user_id=test_admin_user.id
            )
        
        assert "cannot exceed" in str(exc_info.value).lower()
    
    def test_process_refund_zero_amount(self, db_session, test_store, test_admin_user):
        """Test refund with zero amount fails."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-013",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        order.status = "Paid"
        db_session.commit()
        
        with pytest.raises(ValidationError) as exc_info:
            service.process_refund(
                payment_id=payment.id,
                amount=Decimal("0.00"),
                reason="Test",
                user_id=test_admin_user.id
            )
        
        assert "greater than 0" in str(exc_info.value).lower()
    
    def test_process_refund_empty_reason(self, db_session, test_store, test_admin_user):
        """Test refund with empty reason fails."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-014",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        order.status = "Paid"
        db_session.commit()
        
        with pytest.raises(ValidationError) as exc_info:
            service.process_refund(
                payment_id=payment.id,
                amount=Decimal("10.00"),
                reason="",  # Empty reason
                user_id=test_admin_user.id
            )
        
        assert "reason is required" in str(exc_info.value).lower()
    
    def test_process_refund_not_paid(self, db_session, test_store, test_admin_user):
        """Test refunding non-paid payment fails."""
        from domain.models.payment import Payment
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-015",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        # Create unpaid payment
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
        
        service = PaymentService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.process_refund(
                payment_id=payment.id,
                amount=Decimal("10.00"),
                reason="Test",
                user_id=test_admin_user.id
            )
        
        assert "only refund paid" in str(exc_info.value).lower()
    
    def test_void_payment(self, db_session, test_store, test_admin_user):
        """Test voiding an unpaid payment."""
        from domain.models.payment import Payment
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-016",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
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
        
        service = PaymentService(db_session)
        
        voided = service.void_payment(
            payment_id=payment.id,
            reason="Customer cancelled",
            user_id=test_admin_user.id
        )
        
        assert voided.status == "voided"
        assert voided.refund_reason == "Customer cancelled"
        assert voided.refunded_by_user_id == test_admin_user.id
    
    def test_void_payment_not_unpaid(self, db_session, test_store, test_admin_user):
        """Test voiding a paid payment fails."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-017",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        
        with pytest.raises(ValidationError) as exc_info:
            service.void_payment(
                payment_id=payment.id,
                reason="Test",
                user_id=test_admin_user.id
            )
        
        assert "only void unpaid" in str(exc_info.value).lower()
    
    def test_void_payment_empty_reason(self, db_session, test_store, test_admin_user):
        """Test voiding payment with empty reason fails."""
        from domain.models.payment import Payment
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-018",
            source="cashier",
            order_type="walk-in",
            status="New",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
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
        
        service = PaymentService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.void_payment(
                payment_id=payment.id,
                reason="",  # Empty reason
                user_id=test_admin_user.id
            )
        
        assert "reason is required" in str(exc_info.value).lower()
    
    def test_process_refund_multiple_partial(self, db_session, test_store, test_admin_user):
        """Test multiple partial refunds on same payment."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-019",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("100.00"),
            total_amount=Decimal("100.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("100.00"))
        order.status = "Paid"
        db_session.commit()
        
        # First partial refund
        refund1 = service.process_refund(
            payment_id=payment.id,
            amount=Decimal("30.00"),
            reason="First refund",
            user_id=test_admin_user.id
        )
        assert refund1.status == "refunded-partial"
        
        # Refresh payment to get updated status
        db_session.refresh(payment)
        assert payment.status == "refunded-partial"
        
        # Second partial refund on the same payment
        # The service should track cumulative refunds via audit logs
        refund2 = service.process_refund(
            payment_id=payment.id,
            amount=Decimal("40.00"),
            reason="Second refund",
            user_id=test_admin_user.id
        )
        assert refund2.status == "refunded-partial"
        
        # Final refund to complete (remaining: 100 - 30 - 40 = 30)
        # Refresh to get latest state
        db_session.refresh(payment)
        refund3 = service.process_refund(
            payment_id=payment.id,
            amount=Decimal("30.00"),
            reason="Final refund",
            user_id=test_admin_user.id
        )
        # Should be full refund now (30 + 40 + 30 = 100, which equals payment.amount)
        assert refund3.status == "refunded-full"
        
        # Try to refund more - should fail as payment is fully refunded
        db_session.refresh(payment)
        assert payment.status == "refunded-full"
        
        # Can't refund a fully refunded payment
        with pytest.raises(ValidationError) as exc_info:
            service.process_refund(
                payment_id=payment.id,
                amount=Decimal("1.00"),
                reason="Too much",
                user_id=test_admin_user.id
            )
        
        assert "only refund paid" in str(exc_info.value).lower() or "exceeds remaining" in str(exc_info.value).lower()
    
    def test_process_refund_audit_log_parsing_error(self, db_session, test_store, test_admin_user):
        """Test refund with malformed audit log data."""
        from domain.models.audit import AuditLog
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-021",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        order.status = "Paid"
        db_session.commit()
        
        # Create a malformed audit log entry
        audit_log = AuditLog(
            store_id=test_store.id,
            entity_type="Payment",
            entity_id=payment.id,
            action="refund",
            after_json="invalid json {"
        )
        db_session.add(audit_log)
        db_session.commit()
        
        # First refund should still work (malformed log is ignored)
        refund1 = service.process_refund(
            payment_id=payment.id,
            amount=Decimal("20.00"),
            reason="Test refund",
            user_id=test_admin_user.id
        )
        
        assert refund1.status == "refunded-partial"
    
    def test_process_refund_exceeds_remaining_amount(self, db_session, test_store, test_admin_user):
        """Test refund when amount exceeds remaining refundable amount."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-022",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        order.status = "Paid"
        db_session.commit()
        
        # Try to refund more than payment amount
        with pytest.raises(ValidationError) as exc_info:
            service.process_refund(
                payment_id=payment.id,
                amount=Decimal("60.00"),  # More than payment amount
                reason="Test",
                user_id=test_admin_user.id
            )
        
        assert "cannot exceed" in str(exc_info.value).lower() or "exceeds remaining" in str(exc_info.value).lower()
    
    def test_process_refund_exceeds_remaining_after_partial(self, db_session, test_store, test_admin_user):
        """Test refund when amount exceeds remaining after partial refund (line 157)."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-023",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("100.00"),
            total_amount=Decimal("100.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("100.00"))
        order.status = "Paid"
        db_session.commit()
        
        # First partial refund
        service.process_refund(
            payment_id=payment.id,
            amount=Decimal("30.00"),
            reason="First refund",
            user_id=test_admin_user.id
        )
        
        # Try to refund more than remaining (100 - 30 = 70 remaining, try 80)
        with pytest.raises(ValidationError) as exc_info:
            service.process_refund(
                payment_id=payment.id,
                amount=Decimal("80.00"),  # More than remaining 70
                reason="Test",
                user_id=test_admin_user.id
            )
        
        assert "exceeds remaining" in str(exc_info.value).lower()
    
    def test_process_refund_audit_log_json_decode_error(self, db_session, test_store, test_admin_user):
        """Test refund with audit log causing JSONDecodeError (lines 149-150)."""
        from domain.models.audit import AuditLog
        import json
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-024",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        order.status = "Paid"
        db_session.commit()
        
        # First refund to make payment "refunded-partial" (this triggers the audit log query path)
        refund1 = service.process_refund(
            payment_id=payment.id,
            amount=Decimal("20.00"),
            reason="First refund",
            user_id=test_admin_user.id
        )
        assert refund1.status == "refunded-partial"
        db_session.refresh(payment)
        
        # Create audit log with invalid JSON string to trigger JSONDecodeError
        # This will be caught by the exception handler at lines 149-150 when processing second refund
        audit_log = AuditLog(
            store_id=test_store.id,
            entity_type="Payment",
            entity_id=payment.id,
            action="refund",
            after_json='{"amount": invalid}'  # Invalid JSON - will raise JSONDecodeError
        )
        db_session.add(audit_log)
        db_session.commit()
        
        # Second refund - this will query refund_logs and hit the exception handler (lines 149-150)
        refund2 = service.process_refund(
            payment_id=payment.id,
            amount=Decimal("10.00"),
            reason="Second refund",
            user_id=test_admin_user.id
        )
        
        assert refund2.status == "refunded-partial"
    
    def test_process_refund_audit_log_value_error(self, db_session, test_store, test_admin_user):
        """Test refund with audit log causing ValueError (lines 149-150)."""
        from domain.models.audit import AuditLog
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-025",
            source="cashier",
            order_type="walk-in",
            status="Pending for Bill",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = PaymentService(db_session)
        payment = service.create_payment(order.id, "cash", Decimal("50.00"))
        order.status = "Paid"
        db_session.commit()
        
        # First refund to make payment "refunded-partial" (this triggers the audit log query path)
        refund1 = service.process_refund(
            payment_id=payment.id,
            amount=Decimal("20.00"),
            reason="First refund",
            user_id=test_admin_user.id
        )
        assert refund1.status == "refunded-partial"
        db_session.refresh(payment)
        
        # Create audit log with after_json that causes InvalidOperation when converting to Decimal
        # This will be caught by the exception handler at lines 149-150 when processing second refund
        audit_log = AuditLog(
            store_id=test_store.id,
            entity_type="Payment",
            entity_id=payment.id,
            action="refund",
            after_json='{"amount": "not_a_number"}'  # Will cause InvalidOperation when converting to Decimal
        )
        db_session.add(audit_log)
        db_session.commit()
        
        # Second refund - this will query refund_logs and hit the exception handler (lines 149-150)
        refund2 = service.process_refund(
            payment_id=payment.id,
            amount=Decimal("10.00"),
            reason="Second refund",
            user_id=test_admin_user.id
        )
        
        assert refund2.status == "refunded-partial"
