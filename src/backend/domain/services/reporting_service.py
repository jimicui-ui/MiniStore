"""
Reporting service for generating business reports.
"""
from datetime import datetime, timedelta, timezone, date
from decimal import Decimal
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from domain.models.order import Order, OrderItem
from domain.models.payment import Payment
from domain.models.product import Product
from domain.exceptions import NotFoundError


class ReportingService:
    """Service for reporting operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_orders_summary(
        self,
        store_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        status: Optional[str] = None,
        order_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get order summary report."""
        query = self.db.query(Order)
        
        if store_id:
            query = query.filter(Order.store_id == store_id)
        if start_date:
            query = query.filter(Order.created_at >= start_date)
        if end_date:
            query = query.filter(Order.created_at <= end_date)
        if status:
            query = query.filter(Order.status == status)
        if order_type:
            query = query.filter(Order.order_type == order_type)
        
        orders = query.all()
        
        total_orders = len(orders)
        total_revenue = sum(order.total_amount for order in orders)
        total_tax = sum(order.tax_amount for order in orders)
        total_discounts = sum(order.discount_amount for order in orders)
        
        # Group by status
        status_counts = {}
        for order in orders:
            status_counts[order.status] = status_counts.get(order.status, 0) + 1
        
        # Group by order type
        type_counts = {}
        for order in orders:
            type_counts[order.order_type] = type_counts.get(order.order_type, 0) + 1
        
        return {
            "total_orders": total_orders,
            "total_revenue": float(total_revenue),
            "total_tax": float(total_tax),
            "total_discounts": float(total_discounts),
            "status_breakdown": status_counts,
            "type_breakdown": type_counts,
            "date_range": {
                "start": start_date.isoformat() if start_date else None,
                "end": end_date.isoformat() if end_date else None
            }
        }
    
    def get_daily_orders_report(
        self,
        store_id: Optional[int] = None,
        date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Get daily order report."""
        if not date:
            date = datetime.now(timezone.utc).date()
        
        if isinstance(date, datetime):
            date = date.date()
        
        start_of_day = datetime.combine(date, datetime.min.time())
        end_of_day = datetime.combine(date, datetime.max.time())
        
        query = self.db.query(Order).filter(
            Order.created_at >= start_of_day,
            Order.created_at <= end_of_day
        )
        
        if store_id:
            query = query.filter(Order.store_id == store_id)
        
        orders = query.all()
        
        total_orders = len(orders)
        total_revenue = sum(order.total_amount for order in orders)
        total_items = sum(sum(item.quantity for item in order.items) for order in orders)
        
        # Hourly breakdown
        hourly_breakdown = {}
        for order in orders:
            hour = order.created_at.hour
            hourly_breakdown[hour] = hourly_breakdown.get(hour, 0) + 1
        
        return {
            "date": date.isoformat(),
            "total_orders": total_orders,
            "total_revenue": float(total_revenue),
            "total_items": total_items,
            "hourly_breakdown": hourly_breakdown
        }

    def get_daily_summary(
        self,
        store_id: Optional[int] = None,
        target_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Get daily summary for owner: orders, revenue, tax, discounts, payment methods for one day."""
        if not target_date:
            target_date = datetime.now(timezone.utc).date()
        if isinstance(target_date, datetime):
            target_date = target_date.date()
        start = datetime.combine(target_date, datetime.min.time())
        end = datetime.combine(target_date, datetime.max.time())
        summary = self.get_orders_summary(
            store_id=store_id,
            start_date=start,
            end_date=end
        )
        sales = self.get_sales_report(
            store_id=store_id,
            start_date=start,
            end_date=end
        )
        return {
            "date": target_date.isoformat(),
            "total_orders": summary["total_orders"],
            "total_revenue": summary["total_revenue"],
            "total_tax": sales["total_tax"],
            "total_discounts": sales["total_discounts"],
            "payment_methods": sales["payment_methods"],
        }

    def get_sales_report(
        self,
        store_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get sales report (revenue, tax, discounts)."""
        query = self.db.query(Order).filter(Order.status.in_(["Paid", "Completed", "Done"]))
        
        if store_id:
            query = query.filter(Order.store_id == store_id)
        if start_date:
            query = query.filter(Order.created_at >= start_date)
        if end_date:
            query = query.filter(Order.created_at <= end_date)
        
        orders = query.all()
        
        total_revenue = sum(order.total_amount for order in orders)
        total_tax = sum(order.tax_amount for order in orders)
        total_discounts = sum(order.discount_amount for order in orders)
        total_subtotal = sum(order.subtotal_amount for order in orders)
        
        # Payment method breakdown
        payment_methods = {}
        for order in orders:
            payments = self.db.query(Payment).filter(Payment.order_id == order.id).all()
            for payment in payments:
                method = payment.method
                payment_methods[method] = payment_methods.get(method, Decimal("0.00")) + payment.amount
        
        return {
            "total_revenue": float(total_revenue),
            "total_subtotal": float(total_subtotal),
            "total_tax": float(total_tax),
            "total_discounts": float(total_discounts),
            "payment_methods": {k: float(v) for k, v in payment_methods.items()},
            "date_range": {
                "start": start_date.isoformat() if start_date else None,
                "end": end_date.isoformat() if end_date else None
            }
        }
    
    def export_report(
        self,
        report_type: str,
        format: str,
        store_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        date: Optional[date] = None
    ) -> bytes:
        """Export report in specified format (CSV, PDF, etc.)."""
        if report_type == "orders_summary":
            data = self.get_orders_summary(store_id, start_date, end_date)
        elif report_type == "daily_orders":
            data = self.get_daily_orders_report(store_id, date)
        elif report_type == "sales":
            data = self.get_sales_report(store_id, start_date, end_date)
        else:
            raise NotFoundError("ReportType", report_type)
        
        if format == "csv":
            return self._export_csv(data, report_type)
        elif format == "json":
            import json
            return json.dumps(data, indent=2).encode('utf-8')
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def _export_csv(self, data: Dict[str, Any], report_type: str) -> bytes:
        """Export data to CSV format."""
        import csv
        from io import StringIO
        
        output = StringIO()
        writer = csv.writer(output)
        
        if report_type == "orders_summary":
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Orders", data["total_orders"]])
            writer.writerow(["Total Revenue", data["total_revenue"]])
            writer.writerow(["Total Tax", data["total_tax"]])
            writer.writerow(["Total Discounts", data["total_discounts"]])
        elif report_type == "daily_orders":
            writer.writerow(["Date", data.get("date", "")])
            writer.writerow(["Total Orders", data.get("total_orders", 0)])
            writer.writerow(["Total Revenue", data.get("total_revenue", 0)])
            writer.writerow(["Total Items", data.get("total_items", 0)])
        elif report_type == "sales":
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Revenue", data["total_revenue"]])
            writer.writerow(["Total Tax", data["total_tax"]])
            writer.writerow(["Total Discounts", data["total_discounts"]])
        
        return output.getvalue().encode('utf-8')

