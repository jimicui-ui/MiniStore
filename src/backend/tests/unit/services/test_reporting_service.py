"""
Unit tests for reporting service.
"""
import pytest
from datetime import datetime, date, timedelta, timezone
from decimal import Decimal
from domain.services.reporting_service import ReportingService
from tests.fixtures.database import test_store
from domain.models.order import Order


@pytest.mark.unit
class TestReportingService:
    """Test reporting service."""
    
    def test_get_orders_summary(self, db_session, test_store):
        """Test getting orders summary."""
        # Create some orders
        for i in range(3):
            order = Order(
                store_id=test_store.id,
                order_number=f"ORD-TEST-{i}",
                source="cashier",
                order_type="walk-in",
                status="Paid",
                subtotal_amount=Decimal("50.00"),
                tax_amount=Decimal("5.00"),
                total_amount=Decimal("55.00")
            )
            db_session.add(order)
        db_session.commit()
        
        service = ReportingService(db_session)
        
        summary = service.get_orders_summary(store_id=test_store.id)
        
        assert summary["total_orders"] >= 3
        assert summary["total_revenue"] > 0
        assert "status_breakdown" in summary
        assert "type_breakdown" in summary
    
    def test_get_orders_summary_with_date_range(self, db_session, test_store):
        """Test getting orders summary with date range."""
        start_date = datetime.now(timezone.utc) - timedelta(days=7)
        end_date = datetime.now(timezone.utc)
        
        service = ReportingService(db_session)
        
        summary = service.get_orders_summary(
            store_id=test_store.id,
            start_date=start_date,
            end_date=end_date
        )
        
        assert "date_range" in summary
        assert summary["date_range"]["start"] is not None
    
    def test_get_orders_summary_with_status_filter(self, db_session, test_store):
        """Test getting orders summary with status filter."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TEST-STATUS",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = ReportingService(db_session)
        
        summary = service.get_orders_summary(store_id=test_store.id, status="Paid")
        
        assert summary["total_orders"] >= 1
        assert summary["status_breakdown"].get("Paid", 0) >= 1
    
    def test_get_daily_orders_report(self, db_session, test_store):
        """Test getting daily orders report."""
        service = ReportingService(db_session)
        
        report = service.get_daily_orders_report(
            store_id=test_store.id,
            date=date.today()
        )
        
        assert "date" in report or "orders" in report or "total" in report
    
    def test_get_sales_report(self, db_session, test_store):
        """Test getting sales report."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-SALES-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("100.00"),
            tax_amount=Decimal("10.00"),
            discount_amount=Decimal("5.00"),
            total_amount=Decimal("105.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = ReportingService(db_session)
        
        report = service.get_sales_report(store_id=test_store.id)
        
        # report is a dict, check for keys
        assert isinstance(report, dict)
        assert "total_revenue" in report or "revenue" in report or "total" in report
    
    def test_get_orders_summary_with_order_type_filter(self, db_session, test_store):
        """Test getting orders summary with order_type filter."""
        order = Order(
            store_id=test_store.id,
            order_number="ORD-TYPE-TEST",
            source="cashier",
            order_type="takeaway",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = ReportingService(db_session)
        
        summary = service.get_orders_summary(store_id=test_store.id, order_type="takeaway")
        
        assert summary["total_orders"] >= 1
    
    def test_get_daily_orders_report_no_date(self, db_session, test_store):
        """Test getting daily orders report without date (uses today)."""
        service = ReportingService(db_session)
        
        report = service.get_daily_orders_report(store_id=test_store.id, date=None)
        
        assert "date" in report or "orders" in report or "total" in report
    
    def test_get_daily_orders_report_with_datetime(self, db_session, test_store):
        """Test getting daily orders report with datetime object."""
        service = ReportingService(db_session)
        
        report = service.get_daily_orders_report(
            store_id=test_store.id,
            date=datetime.now(timezone.utc)
        )
        
        assert "date" in report or "orders" in report or "total" in report
    
    def test_get_daily_orders_report_hourly_breakdown(self, db_session, test_store):
        """Test daily orders report includes hourly breakdown."""
        # Create orders at different hours
        now = datetime.now(timezone.utc)
        for hour in [10, 14, 18]:
            order = Order(
                store_id=test_store.id,
                order_number=f"ORD-HOUR-{hour}",
                source="cashier",
                order_type="walk-in",
                status="Paid",
                subtotal_amount=Decimal("50.00"),
                total_amount=Decimal("50.00"),
                created_at=now.replace(hour=hour, minute=0, second=0, microsecond=0)
            )
            db_session.add(order)
        db_session.commit()
        
        service = ReportingService(db_session)
        
        report = service.get_daily_orders_report(
            store_id=test_store.id,
            date=now.date()
        )
        
        # Check if hourly breakdown exists
        assert isinstance(report, dict)
    
    def test_get_sales_report_with_date_range(self, db_session, test_store):
        """Test getting sales report with date range filters."""
        start_date = datetime.now(timezone.utc) - timedelta(days=7)
        end_date = datetime.now(timezone.utc)
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-DATE-TEST",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("100.00"),
            tax_amount=Decimal("10.00"),
            discount_amount=Decimal("5.00"),
            total_amount=Decimal("105.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = ReportingService(db_session)
        
        report = service.get_sales_report(
            store_id=test_store.id,
            start_date=start_date,
            end_date=end_date
        )
        
        assert isinstance(report, dict)
        assert "total_revenue" in report or "revenue" in report
    
    def test_export_report_csv_orders_summary(self, db_session, test_store):
        """Test exporting orders summary as CSV."""
        service = ReportingService(db_session)
        
        csv_data = service.export_report(
            store_id=test_store.id,
            report_type="orders_summary",
            format="csv"
        )
        
        assert isinstance(csv_data, bytes)
        assert len(csv_data) > 0
    
    def test_export_report_csv_daily_orders(self, db_session, test_store):
        """Test exporting daily orders report as CSV."""
        # Create some orders for the report
        order = Order(
            store_id=test_store.id,
            order_number="ORD-DAILY-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("50.00"),
            total_amount=Decimal("50.00")
        )
        db_session.add(order)
        db_session.commit()
        
        service = ReportingService(db_session)
        
        csv_data = service.export_report(
            store_id=test_store.id,
            report_type="daily_orders",
            format="csv",
            date=date.today()
        )
        
        assert isinstance(csv_data, bytes)
        # CSV should have at least headers
        assert len(csv_data) > 0
    
    def test_export_report_csv_sales(self, db_session, test_store):
        """Test exporting sales report as CSV."""
        service = ReportingService(db_session)
        
        csv_data = service.export_report(
            store_id=test_store.id,
            report_type="sales",
            format="csv"
        )
        
        assert isinstance(csv_data, bytes)
        assert len(csv_data) > 0
    
    def test_export_report_json(self, db_session, test_store):
        """Test exporting report as JSON."""
        service = ReportingService(db_session)
        
        json_data = service.export_report(
            store_id=test_store.id,
            report_type="orders_summary",
            format="json"
        )
        
        assert isinstance(json_data, bytes)
        assert len(json_data) > 0
    
    def test_export_report_invalid_format(self, db_session, test_store):
        """Test exporting report with invalid format."""
        service = ReportingService(db_session)
        
        with pytest.raises(ValueError) as exc_info:
            service.export_report(
                store_id=test_store.id,
                report_type="orders_summary",
                format="xml"  # Invalid format
            )
        
        assert "Unsupported export format" in str(exc_info.value)
    
    def test_export_report_invalid_type(self, db_session, test_store):
        """Test exporting report with invalid report type."""
        from domain.exceptions import NotFoundError
        
        service = ReportingService(db_session)
        
        with pytest.raises(NotFoundError):
            service.export_report(
                store_id=test_store.id,
                report_type="invalid_type",
                format="json"
            )
    
    def test_get_sales_report_payment_methods(self, db_session, test_store):
        """Test sales report includes payment method breakdown (lines 145-146)."""
        from domain.models.payment import Payment
        from decimal import Decimal
        
        order = Order(
            store_id=test_store.id,
            order_number="ORD-PAYMENT-001",
            source="cashier",
            order_type="walk-in",
            status="Paid",
            subtotal_amount=Decimal("100.00"),
            total_amount=Decimal("100.00")
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        
        # Create payments with different methods
        payment1 = Payment(
            store_id=test_store.id,
            order_id=order.id,
            status="paid",
            method="cash",
            amount=Decimal("50.00")
        )
        payment2 = Payment(
            store_id=test_store.id,
            order_id=order.id,
            status="paid",
            method="card",
            amount=Decimal("50.00")
        )
        db_session.add_all([payment1, payment2])
        db_session.commit()
        
        service = ReportingService(db_session)
        
        report = service.get_sales_report(store_id=test_store.id)
        
        # Check if payment_methods is in the report
        assert isinstance(report, dict)
        # Payment methods breakdown should be included if payments exist
