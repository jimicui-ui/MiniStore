"""
Table service for dining table management.
"""
from typing import Optional, List
from sqlalchemy.orm import Session

from domain.models.dining_table import DiningTable, TableQRCode
from domain.exceptions import NotFoundError, ValidationError


class TableService:
    """Service for table operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_table(self, table_id: int) -> DiningTable:
        """Get table by ID."""
        table = self.db.query(DiningTable).filter(DiningTable.id == table_id).first()
        if not table:
            raise NotFoundError("DiningTable", table_id)
        return table
    
    def list_tables(
        self,
        store_id: int,
        is_active: Optional[bool] = None
    ) -> List[DiningTable]:
        """List tables for a store."""
        query = self.db.query(DiningTable).filter(DiningTable.store_id == store_id)
        
        if is_active is not None:
            query = query.filter(DiningTable.is_active == is_active)
        
        return query.order_by(DiningTable.name_or_number).all()
    
    def create_table(
        self,
        store_id: int,
        name_or_number: str,
        area: Optional[str] = None,
        capacity: Optional[int] = None,
        is_active: bool = True
    ) -> DiningTable:
        """Create a new dining table."""
        table = DiningTable(
            store_id=store_id,
            name_or_number=name_or_number,
            area=area,
            capacity=capacity,
            is_active=is_active
        )
        self.db.add(table)
        self.db.commit()
        self.db.refresh(table)
        return table
    
    def update_table(
        self,
        table_id: int,
        name_or_number: Optional[str] = None,
        area: Optional[str] = None,
        capacity: Optional[int] = None,
        is_active: Optional[bool] = None
    ) -> DiningTable:
        """Update table."""
        table = self.get_table(table_id)
        
        if name_or_number is not None:
            table.name_or_number = name_or_number
        if area is not None:
            table.area = area
        if capacity is not None:
            table.capacity = capacity
        if is_active is not None:
            table.is_active = is_active
        
        self.db.commit()
        self.db.refresh(table)
        return table
    
    def delete_table(self, table_id: int) -> None:
        """Delete/disable table."""
        table = self.get_table(table_id)
        table.is_active = False
        self.db.commit()
    
    def resolve_qr_code(self, code: str) -> dict:
        """Resolve QR code to store/table context."""
        qr = self.db.query(TableQRCode).filter(
            TableQRCode.code == code,
            TableQRCode.is_active == True
        ).first()
        
        if not qr:
            raise NotFoundError("QRCode", code)
        
        result = {
            "store_id": qr.store_id,
            "table_id": qr.table_id
        }
        
        if qr.table_id:
            table = self.get_table(qr.table_id)
            result["table"] = {
                "id": table.id,
                "name_or_number": table.name_or_number,
                "area": table.area
            }
        
        return result

