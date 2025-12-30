"""
Base database model class.
All SQLAlchemy models should inherit from this base class.
"""
from datetime import datetime, timezone
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def utcnow():
    """Get current UTC datetime. Compatible with SQLite and other databases."""
    return datetime.now(timezone.utc)


