"""
Unit tests for reporting service.
"""
import pytest
from datetime import datetime, date, timedelta
from decimal import Decimal
from domain.services.reporting_service import ReportingService
from domain.models.payment import Payment


def test_get_orders_summary(db_session, test_store):
    """Test getting orders summary."""
    from tests.conftest import create_test_order
    from decimal import Decimal
    
    # Create test orders
    order1 = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    order1.tax_amount = Decimal("5.00")
    order1.discount_amount = Decimal("0.00")
    
    order2 = create_test_order(db_session, test_store.id, "takeout", "Completed", 30.00)
    order2.tax_amount = Decimal("3.00")
    order2.discount_amount = Decimal("5.00")
    
    db_session.commit()
    
    service = ReportingService(db_session)
    summary = service.get_orders_summary(store_id=test_store.id)
    
    assert summary["total_orders"] == 2
    assert summary["total_revenue"] == 80.0
    assert summary["total_tax"] == 8.0
    assert summary["total_discounts"] == 5.0
    assert "status_breakdown" in summary
    assert "type_breakdown" in summary


def test_get_orders_summary_with_filters(db_session, test_store):
    """Test getting orders summary with date filters."""
    from tests.conftest import create_test_order
    from decimal import Decimal
    
    # Create orders with different dates
    order1 = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    order1.tax_amount = Decimal("5.00")
    order1.discount_amount = Decimal("0.00")
    order1.created_at = datetime.now() - timedelta(days=2)
    
    order2 = create_test_order(db_session, test_store.id, "takeout", "Paid", 30.00)
    order2.tax_amount = Decimal("3.00")
    order2.discount_amount = Decimal("0.00")
    order2.created_at = datetime.now()
    
    db_session.commit()
    
    service = ReportingService(db_session)
    start_date = datetime.now() - timedelta(days=1)
    end_date = datetime.now() + timedelta(days=1)
    
    summary = service.get_orders_summary(
        store_id=test_store.id,
        start_date=start_date,
        end_date=end_date,
        status="Paid"
    )
    
    assert summary["total_orders"] == 1
    assert summary["total_revenue"] == 30.0


def test_get_daily_orders_report(db_session, test_store):
    """Test getting daily orders report."""
    from tests.conftest import create_test_order
    from decimal import Decimal
    
    today = date.today()
    order = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    order.tax_amount = Decimal("5.00")
    order.discount_amount = Decimal("0.00")
    order.created_at = datetime.combine(today, datetime.min.time())
    db_session.commit()
    
    service = ReportingService(db_session)
    report = service.get_daily_orders_report(store_id=test_store.id, date=today)
    
    assert report["total_orders"] == 1
    assert report["total_revenue"] == 50.0
    assert "hourly_breakdown" in report


def test_get_sales_report(db_session, test_store):
    """Test getting sales report."""
    from tests.conftest import create_test_order
    from decimal import Decimal
    
    order = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    order.tax_amount = Decimal("5.00")
    order.discount_amount = Decimal("0.00")
    db_session.commit()
    db_session.refresh(order)
    
    payment = Payment(
        store_id=test_store.id,
        order_id=order.id,
        method="cash",
        amount=Decimal("50.00"),
        currency="USD",
        status="paid"
    )
    db_session.add(payment)
    db_session.commit()
    
    service = ReportingService(db_session)
    report = service.get_sales_report(store_id=test_store.id)
    
    assert report["total_revenue"] == 50.0
    assert report["total_tax"] == 5.0
    assert "payment_methods" in report


def test_export_report_csv(db_session, test_store):
    """Test exporting report as CSV."""
    from tests.conftest import create_test_order
    from decimal import Decimal
    
    order = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    order.tax_amount = Decimal("5.00")
    order.discount_amount = Decimal("0.00")
    db_session.commit()
    
    service = ReportingService(db_session)
    csv_data = service.export_report(
        report_type="orders_summary",
        format="csv",
        store_id=test_store.id
    )
    
    # Service returns bytes, decode to string
    if isinstance(csv_data, bytes):
        csv_data = csv_data.decode('utf-8')
    assert isinstance(csv_data, str)
    assert "total_orders" in csv_data or "Order" in csv_data


def test_export_report_json(db_session, test_store):
    """Test exporting report as JSON."""
    from tests.conftest import create_test_order
    from decimal import Decimal
    
    order = create_test_order(db_session, test_store.id, "dine_in", "Paid", 50.00)
    order.tax_amount = Decimal("5.00")
    order.discount_amount = Decimal("0.00")
    db_session.commit()
    
    service = ReportingService(db_session)
    json_data = service.export_report(
        report_type="orders_summary",
        format="json",
        store_id=test_store.id
    )
    
    # Service returns bytes, decode to string
    if isinstance(json_data, bytes):
        json_data = json_data.decode('utf-8')
    assert isinstance(json_data, str)
    import json
    parsed = json.loads(json_data)
    assert "total_orders" in parsed or isinstance(parsed, list)

