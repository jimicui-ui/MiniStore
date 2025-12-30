"""
Audit logging utilities for tracking critical operations.
"""
import json
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from domain.models.audit import AuditLog
from utils.logger import get_logger

logger = get_logger(__name__)


def log_audit_event(
    db: Session,
    store_id: int,
    actor_user_id: int,
    entity_type: str,
    action: str,
    entity_id: Optional[int] = None,
    before_json: Optional[Dict[str, Any]] = None,
    after_json: Optional[Dict[str, Any]] = None,
    notes: Optional[str] = None
) -> AuditLog:
    """
    Log an audit event to the database.
    
    Args:
        db: Database session
        store_id: Store ID
        actor_user_id: User ID performing the action
        entity_type: Type of entity (e.g., "Order", "Product", "User")
        action: Action performed (e.g., "create", "update", "delete")
        entity_id: ID of the entity (optional)
        before_json: State before the action (optional)
        after_json: State after the action (optional)
        notes: Additional notes (optional, stored in after_json if provided)
    
    Returns:
        AuditLog: Created audit log entry
    """
    # Store notes in after_json if provided, since AuditLog model doesn't have notes field
    if notes:
        if after_json and isinstance(after_json, dict):
            after_json = {**after_json, "_notes": notes}
        else:
            after_json = {"_notes": notes}
    
    audit_log = AuditLog(
        store_id=store_id,
        actor_user_id=actor_user_id,
        entity_type=entity_type,
        action=action,
        entity_id=entity_id or 0,  # entity_id is required
        before_json=json.dumps(before_json) if before_json else None,
        after_json=json.dumps(after_json) if after_json else None
    )
    
    db.add(audit_log)
    db.commit()
    db.refresh(audit_log)
    
    logger.info(
        f"Audit: {action} {entity_type} {entity_id} by user {actor_user_id} "
        f"in store {store_id}"
    )
    
    return audit_log

