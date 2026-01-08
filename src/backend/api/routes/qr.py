"""
QR code resolution API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from api.dependencies import get_db
from api.schemas.tables import QRCodeResolveResponse
from domain.services.table_service import TableService
from domain.models.store import Store

router = APIRouter(prefix="/qr", tags=["qr"])


class TableValidateRequest(BaseModel):
    """Table validation request schema."""
    store_id: int
    table_number: str


class EmailValidateRequest(BaseModel):
    """Email validation request schema."""
    email: EmailStr


class WalkInRequest(BaseModel):
    """Walk-in request schema."""
    store_id: int


@router.get("/{code}", response_model=QRCodeResolveResponse, status_code=status.HTTP_200_OK)
async def resolve_qr_code(
    code: str,
    db: Session = Depends(get_db)
):
    """Resolve QR code to store/table context."""
    service = TableService(db)
    result = service.resolve_qr_code(code)
    return result


@router.post("/validate-table", status_code=status.HTTP_200_OK)
async def validate_table(
    request: TableValidateRequest,
    db: Session = Depends(get_db)
):
    """Validate table number and return store/table context."""
    from domain.models.dining_table import DiningTable
    
    table = db.query(DiningTable).filter(
        DiningTable.store_id == request.store_id,
        DiningTable.name_or_number == request.table_number,
        DiningTable.is_active == True
    ).first()
    
    if not table:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Table not found or inactive"
        )
    
    response = QRCodeResolveResponse(
        store_id=request.store_id,
        table_id=table.id,
        table={
            "id": table.id,
            "name_or_number": table.name_or_number,
            "area": table.area
        }
    )
    return {"data": response.model_dump()}


@router.post("/validate-email", status_code=status.HTTP_200_OK)
async def validate_email(
    request: EmailValidateRequest,
    db: Session = Depends(get_db)
):
    """Validate email for takeout ordering context."""
    # Email validation is done by Pydantic
    return {
        "email": request.email,
        "valid": True
    }


@router.post("/walk-in", status_code=status.HTTP_200_OK)
async def walk_in(
    request: WalkInRequest,
    db: Session = Depends(get_db)
):
    """Start walk-in/counter ordering context."""
    store = db.query(Store).filter(Store.id == request.store_id).first()
    
    if not store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Store not found"
        )
    
    return {
        "store_id": request.store_id,
        "order_type": "walk-in"
    }

