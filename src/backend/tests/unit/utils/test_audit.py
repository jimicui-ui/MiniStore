"""
Unit tests for audit logging utilities.
"""
import pytest
from utils.audit import log_audit_event
from tests.fixtures.database import test_store, test_admin_user


@pytest.mark.unit
class TestAuditLogging:
    """Test audit logging functions."""
    
    def test_log_audit_event(self, db_session, test_store, test_admin_user):
        """Test logging an audit event."""
        audit_log = log_audit_event(
            db=db_session,
            store_id=test_store.id,
            actor_user_id=test_admin_user.id,
            entity_type="Order",
            action="create",
            entity_id=123,
            after_json={"status": "New"}
        )
        
        assert audit_log.id is not None
        assert audit_log.store_id == test_store.id
        assert audit_log.actor_user_id == test_admin_user.id
        assert audit_log.entity_type == "Order"
        assert audit_log.action == "create"
        assert audit_log.entity_id == 123
    
    def test_log_audit_event_with_before_after(self, db_session, test_store, test_admin_user):
        """Test logging audit event with before and after states."""
        before = {"status": "New"}
        after = {"status": "Paid"}
        
        audit_log = log_audit_event(
            db=db_session,
            store_id=test_store.id,
            actor_user_id=test_admin_user.id,
            entity_type="Order",
            action="update",
            entity_id=123,
            before_json=before,
            after_json=after
        )
        
        assert audit_log.before_json is not None
        assert audit_log.after_json is not None
        assert "New" in audit_log.before_json
        assert "Paid" in audit_log.after_json
    
    def test_log_audit_event_with_notes(self, db_session, test_store, test_admin_user):
        """Test logging audit event with notes."""
        audit_log = log_audit_event(
            db=db_session,
            store_id=test_store.id,
            actor_user_id=test_admin_user.id,
            entity_type="Payment",
            action="refund",
            entity_id=456,
            after_json={"amount": 50.00},
            notes="Customer requested refund"
        )
        
        assert audit_log.after_json is not None
        assert "_notes" in audit_log.after_json or "Customer requested refund" in audit_log.after_json
    
    def test_log_audit_event_no_entity_id(self, db_session, test_store, test_admin_user):
        """Test logging audit event without entity ID."""
        audit_log = log_audit_event(
            db=db_session,
            store_id=test_store.id,
            actor_user_id=test_admin_user.id,
            entity_type="System",
            action="config_change"
        )
        
        assert audit_log.entity_id == 0  # Default value
    
    def test_log_audit_event_notes_without_after_json(self, db_session, test_store, test_admin_user):
        """Test logging audit event with notes but no after_json (line 48)."""
        audit_log = log_audit_event(
            db=db_session,
            store_id=test_store.id,
            actor_user_id=test_admin_user.id,
            entity_type="Order",
            action="create",
            entity_id=123,
            notes="Test notes without after_json"
        )
        
        assert audit_log.after_json is not None
        assert "_notes" in audit_log.after_json or "Test notes" in audit_log.after_json
