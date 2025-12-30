"""
Table management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.tables import (
    TableCreate,
    TableUpdate,
    TableResponse
)
from domain.services.table_service import TableService
from domain.models.user import User

router = APIRouter(prefix="/tables", tags=["tables"])


@router.get("/stores/{store_id}/tables", response_model=List[TableResponse], status_code=status.HTTP_200_OK)
async def list_tables(
    store_id: int,
    is_active: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List dining tables."""
    service = TableService(db)
    tables = service.list_tables(store_id, is_active)
    return tables


@router.get("/{table_id}", response_model=TableResponse, status_code=status.HTTP_200_OK)
async def get_table(
    table_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get table details."""
    service = TableService(db)
    table = service.get_table(table_id)
    return table


@router.post("/stores/{store_id}/tables", response_model=TableResponse, status_code=status.HTTP_201_CREATED)
async def create_table(
    store_id: int,
    table_data: TableCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create dining table."""
    service = TableService(db)
    table = service.create_table(
        store_id=store_id,
        name_or_number=table_data.name_or_number,
        area=table_data.area,
        capacity=table_data.capacity,
        is_active=table_data.is_active
    )
    return table


@router.put("/{table_id}", response_model=TableResponse, status_code=status.HTTP_200_OK)
async def update_table(
    table_id: int,
    table_update: TableUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update table."""
    service = TableService(db)
    table = service.update_table(
        table_id=table_id,
        name_or_number=table_update.name_or_number,
        area=table_update.area,
        capacity=table_update.capacity,
        is_active=table_update.is_active
    )
    return table


@router.delete("/{table_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_table(
    table_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete/disable table."""
    service = TableService(db)
    service.delete_table(table_id)
    return None

