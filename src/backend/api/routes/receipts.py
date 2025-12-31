"""
Receipt generation API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from api.dependencies import get_db, get_current_user
from domain.services.order_service import OrderService
from utils.receipt_generator import generate_receipt_html, generate_receipt_pdf
from domain.models.user import User

router = APIRouter(prefix="/orders", tags=["receipts"])


@router.get("/{order_id}/receipt", status_code=status.HTTP_200_OK)
async def get_receipt(
    order_id: int,
    language: str = Query("en", pattern="^(en|fr|zh)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate receipt for order (HTML format for display)."""
    service = OrderService(db)
    order = service.get_order(order_id)
    
    html_content = generate_receipt_html(order, language)
    return Response(content=html_content, media_type="text/html")


@router.get("/{order_id}/receipt.pdf", status_code=status.HTTP_200_OK)
async def get_receipt_pdf(
    order_id: int,
    language: str = Query("en", pattern="^(en|fr|zh)$"),
    format: str = Query("standard", pattern="^(standard|thermal)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate receipt for order (PDF format)."""
    service = OrderService(db)
    order = service.get_order(order_id)
    
    # Eagerly load store relationship to avoid lazy loading issues
    from sqlalchemy.orm import joinedload
    from domain.models.order import Order
    order_with_store = db.query(Order).options(joinedload(Order.store)).filter(Order.id == order_id).first()
    if not order_with_store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    
    printer_width = order_with_store.store.receipt_printer_width if format == "thermal" else None
    pdf_bytes = generate_receipt_pdf(order_with_store, language, format, printer_width)
    return Response(content=pdf_bytes, media_type="application/pdf")

