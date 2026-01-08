"""
Unit tests for table service.
"""
import pytest
from domain.services.table_service import TableService
from domain.exceptions import NotFoundError
from tests.fixtures.database import test_store, test_table


@pytest.mark.unit
class TestTableService:
    """Test table service."""
    
    def test_get_table_success(self, db_session, test_table):
        """Test getting table by ID."""
        service = TableService(db_session)
        
        table = service.get_table(test_table.id)
        
        assert table.id == test_table.id
        assert table.name_or_number == test_table.name_or_number
    
    def test_get_table_not_found(self, db_session):
        """Test getting non-existent table."""
        service = TableService(db_session)
        
        with pytest.raises(NotFoundError):
            service.get_table(99999)
    
    def test_list_tables(self, db_session, test_store, test_table):
        """Test listing tables."""
        service = TableService(db_session)
        
        tables = service.list_tables(test_store.id)
        
        assert len(tables) >= 1
        assert any(t.id == test_table.id for t in tables)
    
    def test_list_tables_with_active_filter(self, db_session, test_store, test_table):
        """Test listing tables with active filter."""
        service = TableService(db_session)
        
        tables = service.list_tables(test_store.id, is_active=True)
        
        assert all(t.is_active is True for t in tables)
    
    def test_create_table(self, db_session, test_store):
        """Test creating a table."""
        service = TableService(db_session)
        
        table = service.create_table(
            store_id=test_store.id,
            name_or_number="Table 10",
            area="Main Dining",
            capacity=4
        )
        
        assert table.id is not None
        assert table.name_or_number == "Table 10"
        assert table.capacity == 4
    
    def test_update_table(self, db_session, test_table):
        """Test updating table."""
        service = TableService(db_session)
        
        updated = service.update_table(
            test_table.id,
            name_or_number="Updated Table",
            capacity=6
        )
        
        assert updated.name_or_number == "Updated Table"
        assert updated.capacity == 6
    
    def test_resolve_qr_code(self, db_session, test_store, test_table):
        """Test resolving QR code."""
        from domain.models.dining_table import TableQRCode
        
        # Create QR code
        qr = TableQRCode(
            store_id=test_store.id,
            table_id=test_table.id,
            code="TEST-QR-CODE-123",
            is_active=True
        )
        db_session.add(qr)
        db_session.commit()
        
        service = TableService(db_session)
        
        result = service.resolve_qr_code("TEST-QR-CODE-123")
        
        assert result is not None
        assert "store_id" in result or hasattr(result, 'store_id')
        assert "table_id" in result or hasattr(result, 'table_id')
    
    def test_update_table_area(self, db_session, test_table):
        """Test updating table area."""
        service = TableService(db_session)
        
        updated = service.update_table(
            test_table.id,
            area="New Area"
        )
        
        assert updated.area == "New Area"
    
    def test_update_table_is_active(self, db_session, test_table):
        """Test updating table is_active status."""
        service = TableService(db_session)
        
        updated = service.update_table(
            test_table.id,
            is_active=False
        )
        
        assert updated.is_active is False
        
        updated2 = service.update_table(
            test_table.id,
            is_active=True
        )
        
        assert updated2.is_active is True
    
    def test_resolve_qr_code_not_found(self, db_session):
        """Test resolving non-existent QR code (line 96)."""
        service = TableService(db_session)
        
        with pytest.raises(NotFoundError):
            service.resolve_qr_code("NONEXISTENT-QR-CODE")
    
    def test_delete_table(self, db_session, test_table):
        """Test deleting/disabling table (lines 84-86)."""
        service = TableService(db_session)
        
        # Verify table is active initially
        assert test_table.is_active is True
        
        # Delete table (should set is_active to False)
        service.delete_table(test_table.id)
        
        # Refresh and verify
        db_session.refresh(test_table)
        assert test_table.is_active is False
