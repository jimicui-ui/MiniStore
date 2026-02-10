"""
Payment service for payment processing, refunds, and voids.
"""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Optional
from sqlalchemy.orm import Session

from domain.models.payment import Payment
from domain.models.order import Order
from domain.models.user import User
from domain.exceptions import ValidationError, NotFoundError, BusinessRuleError


class PaymentService:
    """Service for payment operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_payment(
        self,
        order_id: int,
        method: str,
        amount: Decimal,
        currency: str = "USD",
        reference: Optional[str] = None
    ) -> Payment:
        """Create a payment record."""
        order = self.db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise NotFoundError("Order", order_id)
        
        # Validate payment amount
        if amount <= 0:
            raise ValidationError("Payment amount must be greater than 0")
        
        # Check if order is already paid (payment_status) or fully served (Done)
        if getattr(order, "payment_status", None) == "paid" or order.status in ["Paid", "Completed", "Done"]:
            raise BusinessRuleError("Cannot add payment: order is already paid or fully served")
        
        # Validate method
        valid_methods = ["cash", "card", "other"]
        if method not in valid_methods:
            raise ValidationError(f"Invalid payment method. Valid methods: {valid_methods}")
        
        payment = Payment(
            store_id=order.store_id,
            order_id=order_id,
            status="paid",
            method=method,
            amount=amount,
            currency=currency,
            reference=reference,
            paid_at=datetime.now(timezone.utc)
        )
        self.db.add(payment)

        # Total paid: existing paid payments for this order + this new payment
        existing_paid = self.db.query(Payment).filter(
            Payment.order_id == order_id,
            Payment.status == "paid"
        ).all()
        total_paid = sum((p.amount for p in existing_paid), Decimal("0")) + amount
        order_total = Decimal(str(order.total_amount)) if order.total_amount is not None else Decimal("0")

        # When order is fully paid: set payment_status; only change order status if customer was Pending for Bill.
        # - payment_status = "paid" so UI shows payment separately.
        # - If order was "Pending for Bill" (pay at register) → set order.status = "Done".
        # - If order was "New" (e.g. POS "Submit with paid") → keep order.status = "New" so BOH shows it as new.
        if total_paid >= order_total:
            order.payment_status = "paid"
            if order.status == "Pending for Bill":
                order.status = "Done"

        self.db.commit()
        self.db.refresh(payment)
        return payment
    
    def get_payment(self, payment_id: int) -> Payment:
        """Get payment by ID."""
        payment = self.db.query(Payment).filter(Payment.id == payment_id).first()
        if not payment:
            raise NotFoundError("Payment", payment_id)
        return payment
    
    def list_payments(
        self,
        order_id: Optional[int] = None,
        store_id: Optional[int] = None,
        status: Optional[str] = None,
        method: Optional[str] = None,
        search: Optional[str] = None
    ) -> list[Payment]:
        """List payments with filters."""
        query = self.db.query(Payment)
        
        if order_id:
            query = query.filter(Payment.order_id == order_id)
        if store_id:
            query = query.filter(Payment.store_id == store_id)
        if status:
            query = query.filter(Payment.status == status)
        if method:
            query = query.filter(Payment.method == method)
        if search:
            # Search by order_id (convert search string to int if possible)
            try:
                order_id_search = int(search)
                query = query.filter(Payment.order_id == order_id_search)
            except ValueError:
                # If search is not a number, search in reference field
                query = query.filter(Payment.reference.ilike(f"%{search}%"))
        
        return query.order_by(Payment.created_at.desc()).all()
    
    def process_refund(
        self,
        payment_id: int,
        amount: Decimal,
        reason: str,
        user_id: int
    ) -> Payment:
        """Process refund for a payment."""
        payment = self.get_payment(payment_id)
        
        # Allow refunding paid payments or partially refunded payments
        if payment.status not in ["paid", "refunded-partial"]:
            raise ValidationError("Can only refund paid payments")
        
        if amount <= 0:
            raise ValidationError("Refund amount must be greater than 0")
        
        if amount > payment.amount:
            raise ValidationError("Refund amount cannot exceed payment amount")
        
        # Calculate remaining refundable amount
        # Check if there are other refund payment records for this order
        other_refund_payments = self.db.query(Payment).filter(
            Payment.order_id == payment.order_id,
            Payment.id != payment_id,
            Payment.status.in_(["refunded-full", "refunded-partial"])
        ).all()
        
        total_refunded_from_other_payments = sum(p.amount for p in other_refund_payments)
        
        # For the same payment being refunded multiple times:
        # We need to track cumulative refunds, but without a refunded_amount field,
        # we'll use a workaround: store refunded amount in refund_reason or use audit logs
        # For now, if payment is already refunded-partial, we'll parse the refund_reason
        # to extract previous refund amount, or use a simpler approach
        
        # Simple approach: if already refunded-partial, we can't easily track remaining
        # So we'll check audit logs or use a conservative estimate
        # For this implementation, we'll allow refunding if amount <= payment.amount
        # and rely on business logic to prevent over-refunding
        if payment.status == "refunded-partial":
            # Try to get refunded amount from audit logs
            from domain.models.audit import AuditLog
            refund_logs = self.db.query(AuditLog).filter(
                AuditLog.entity_type == "Payment",
                AuditLog.entity_id == payment_id,
                AuditLog.action == "refund"
            ).all()
            
            # Sum up refund amounts from audit logs
            import json
            total_refunded_this_payment = Decimal("0.00")
            for log in refund_logs:
                if log.after_json:
                    try:
                        after_data = json.loads(log.after_json) if isinstance(log.after_json, str) else log.after_json
                        if isinstance(after_data, dict) and "amount" in after_data:
                            total_refunded_this_payment += Decimal(str(after_data["amount"]))
                    except (ValueError, TypeError, json.JSONDecodeError, InvalidOperation):
                        pass
            
            remaining_amount = payment.amount - total_refunded_this_payment - total_refunded_from_other_payments
        else:
            remaining_amount = payment.amount - total_refunded_from_other_payments
        
        if amount > remaining_amount:
            raise ValidationError(f"Refund amount exceeds remaining refundable amount: {remaining_amount}")
        
        if not reason or not reason.strip():
            raise ValidationError("Refund reason is required")
        
        # Update payment status
        if amount == remaining_amount:
            payment.status = "refunded-full"
        else:
            payment.status = "refunded-partial"
        
        payment.refund_reason = reason
        payment.refunded_by_user_id = user_id
        payment.refunded_at = datetime.now(timezone.utc)
        
        # Log to audit trail
        from utils.audit import log_audit_event
        log_audit_event(
            db=self.db,
            store_id=payment.store_id,
            actor_user_id=user_id,
            entity_type="Payment",
            action="refund",
            entity_id=payment_id,
            after_json={"amount": str(amount), "reason": reason, "status": payment.status},
            notes=f"Refund processed: {amount}"
        )
        
        self.db.commit()
        self.db.refresh(payment)
        return payment
    
    def void_payment(
        self,
        payment_id: int,
        reason: str,
        user_id: int
    ) -> Payment:
        """Void an unpaid payment."""
        payment = self.get_payment(payment_id)
        
        if payment.status != "unpaid":
            raise ValidationError("Can only void unpaid payments")
        
        if not reason or not reason.strip():
            raise ValidationError("Void reason is required")
        
        payment.status = "voided"
        payment.refund_reason = reason
        payment.refunded_by_user_id = user_id
        payment.refunded_at = datetime.now(timezone.utc)
        
        # Log to audit trail
        from utils.audit import log_audit_event
        log_audit_event(
            db=self.db,
            store_id=payment.store_id,
            actor_user_id=user_id,
            entity_type="Payment",
            action="void",
            entity_id=payment_id,
            after_json={"reason": reason, "status": "voided"},
            notes=f"Payment voided: {reason}"
        )
        
        self.db.commit()
        self.db.refresh(payment)
        return payment

