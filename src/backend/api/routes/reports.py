"""
Reporting API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session
from datetime import datetime, date
from typing import Optional

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.reports import (
    OrdersSummaryResponse,
    DailyOrdersResponse,
    DailySummaryResponse,
    SalesReportResponse,
    ExportReportRequest
)
from domain.services.reporting_service import ReportingService
from domain.models.user import User

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/orders/summary", response_model=OrdersSummaryResponse, status_code=status.HTTP_200_OK)
async def get_orders_summary(
    store_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    status: Optional[str] = Query(None),
    order_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Order summary report (date range, filters)."""
    service = ReportingService(db)
    summary = service.get_orders_summary(
        store_id=store_id,
        start_date=start_date,
        end_date=end_date,
        status=status,
        order_type=order_type
    )
    return summary


@router.get("/orders/daily", response_model=DailyOrdersResponse, status_code=status.HTTP_200_OK)
async def get_daily_orders_report(
    store_id: Optional[int] = Query(None),
    date_param: Optional[date] = Query(None, alias="date"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Daily order report."""
    service = ReportingService(db)
    report = service.get_daily_orders_report(store_id=store_id, date=date_param)
    return report


@router.get("/daily-summary", response_model=DailySummaryResponse, status_code=status.HTTP_200_OK)
async def get_daily_summary(
    store_id: Optional[int] = Query(None),
    date_param: Optional[date] = Query(None, alias="date"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Daily summary for owner: today's orders, revenue, tax, discounts, payment breakdown."""
    service = ReportingService(db)
    return service.get_daily_summary(store_id=store_id, target_date=date_param)


@router.get("/sales", response_model=SalesReportResponse, status_code=status.HTTP_200_OK)
async def get_sales_report(
    store_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Sales report (revenue, tax, discounts)."""
    service = ReportingService(db)
    report = service.get_sales_report(
        store_id=store_id,
        start_date=start_date,
        end_date=end_date
    )
    return report


@router.post("/export", status_code=status.HTTP_200_OK)
async def export_report(
    export_request: ExportReportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Export report (format: CSV, JSON)."""
    service = ReportingService(db)
    
    try:
        export_data = service.export_report(
            report_type=export_request.report_type,
            format=export_request.format,
            store_id=export_request.store_id,
            start_date=export_request.start_date,
            end_date=export_request.end_date,
            date=export_request.date
        )
        
        if export_request.format == "csv":
            return Response(
                content=export_data,
                media_type="text/csv",
                headers={"Content-Disposition": f"attachment; filename=report_{export_request.report_type}.csv"}
            )
        elif export_request.format == "json":
            return Response(
                content=export_data,
                media_type="application/json",
                headers={"Content-Disposition": f"attachment; filename=report_{export_request.report_type}.json"}
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export report: {str(e)}"
        )

