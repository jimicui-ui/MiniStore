"""
Reporting schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional, Dict, Any


class OrdersSummaryResponse(BaseModel):
    """Orders summary report response schema."""
    total_orders: int
    total_revenue: float
    total_tax: float
    total_discounts: float
    status_breakdown: Dict[str, int]
    type_breakdown: Dict[str, int]
    date_range: Dict[str, Optional[str]]


class DailyOrdersResponse(BaseModel):
    """Daily orders report response schema."""
    date: str
    total_orders: int
    total_revenue: float
    total_items: int
    hourly_breakdown: Dict[str, int]


class DailySummaryResponse(BaseModel):
    """Daily summary for owner (end-of-day view): orders, revenue, tax, discounts, payment breakdown."""
    date: str
    total_orders: int
    total_revenue: float
    total_tax: float
    total_discounts: float
    payment_methods: Dict[str, float]


class SalesReportResponse(BaseModel):
    """Sales report response schema."""
    total_revenue: float
    total_subtotal: float
    total_tax: float
    total_discounts: float
    payment_methods: Dict[str, float]
    date_range: Dict[str, Optional[str]]


class ExportReportRequest(BaseModel):
    """Export report request schema."""
    report_type: str = Field(..., pattern="^(orders_summary|daily_orders|sales)$")
    format: str = Field(..., pattern="^(csv|json)$")
    store_id: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    date: Optional[date] = None

