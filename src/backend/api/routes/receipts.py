"""
Receipt generation API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from api.dependencies import get_db, get_current_user
from domain.services.order_service import OrderService
from utils.receipt_generator import generate_receipt_text, generate_receipt_html
from domain.models.user import User

router = APIRouter(prefix="/orders", tags=["receipts"])


@router.get("/{order_id}/receipt", status_code=status.HTTP_200_OK)
async def get_receipt(
    order_id: int,
    language: str = Query("en", pattern="^(en|fr|zh)$"),
    format: str = Query("text", pattern="^(text|html)$"),
    printer_width: int = Query(None, description="Printer width in mm (58, 80, or 112)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate receipt for order.
    
    - format=text: Plain text receipt for receipt printer (default)
    - format=html: HTML format for web display
    - printer_width: Receipt printer width in mm (58, 80, or 112). Used only with format=text.
    """
    service = OrderService(db)
    order = service.get_order(order_id)
    
    # Eagerly load store relationship to avoid lazy loading issues
    from sqlalchemy.orm import joinedload
    from domain.models.order import Order as OrderModel
    order_with_store = db.query(OrderModel).options(joinedload(OrderModel.store)).filter(OrderModel.id == order_id).first()
    if not order_with_store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    
    if format == "html":
        # HTML format for web display
        html_content = generate_receipt_html(order_with_store, language)
        return Response(content=html_content, media_type="text/html")
    else:
        # Plain text format for receipt printer
        # Use store's receipt_printer_width if not specified
        printer_width_mm = printer_width or (order_with_store.store.receipt_printer_width if order_with_store.store.receipt_printer_width else None)
        text_content = generate_receipt_text(order_with_store, language, printer_width_mm)
        return Response(content=text_content, media_type="text/plain; charset=utf-8")

