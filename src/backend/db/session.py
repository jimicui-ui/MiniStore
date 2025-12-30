"""
Database session management.
Creates and manages SQLAlchemy database sessions.
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from config import settings
import logging

logger = logging.getLogger(__name__)

# Create database engine
# For MSSQL with pyodbc, we need to handle connection string properly
logger.info(f"Creating database engine with URL: {settings.database_url.split('@')[0]}@***")
try:
    # Use NullPool to avoid connection pooling issues during development
    # This ensures each request gets a fresh connection
    from sqlalchemy.pool import NullPool
    engine = create_engine(
        settings.database_url,
        poolclass=NullPool,  # No connection pooling - fresh connection each time
        pool_pre_ping=True,  # Verify connections before using
        echo=settings.debug,  # Log SQL queries in debug mode
    )
    logger.info("Database engine created successfully")
except Exception as e:
    logger.error(f"Database connection failed: {e}")
    logger.error(f"Connection string: {settings.database_url.split('@')[0]}@***")
    raise

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function for FastAPI to get database session.
    Yields a database session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


