"""
Pytest configuration and shared fixtures for all tests.
"""
import pytest
import os
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient
from httpx import AsyncClient

# Set required environment variables before importing config
os.environ.setdefault("DATABASE_URL", "mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?driver=ODBC+Driver+17+for+SQL+Server")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-for-testing-only-min-32-chars-long")
os.environ.setdefault("ENVIRONMENT", "test")

# Import application components (after env vars are set)
from api.main import app
from db.session import get_db
from config import settings

# Import fixtures so pytest can discover them
from tests.fixtures.database import (  # noqa: F401
    test_store,
    test_role_admin,
    test_role_cashier,
    test_role_backofhouse,
    test_admin_user,
    test_cashier_user,
    test_category,
    test_product,
    test_table,
)
from tests.fixtures.users import (  # noqa: F401
    admin_token,
    cashier_token,
    admin_headers,
    cashier_headers,
)


# Test database URL - Uses MSSQL with provided credentials
# Server: localhost:1433 | User: sa | Password: Admin123 | Database: MiniStore
# Encrypt=no is used by default so local SQL Server without TLS works.
# Override TEST_DATABASE_URL to use a different server or add/remove options.
_TEST_DEFAULT = (
    "mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?"
    "driver=ODBC+Driver+17+for+SQL+Server&Encrypt=no"
)
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", _TEST_DEFAULT)


@pytest.fixture(scope="session")
def test_engine():
    """
    Create test database engine.
    Uses MSSQL at localhost:1433 with sa/Admin123 credentials.
    Configured for proper transaction handling in tests.
    """
    from sqlalchemy.pool import NullPool
    
    engine = create_engine(
        TEST_DATABASE_URL,
        poolclass=NullPool,  # No connection pooling for tests
        pool_pre_ping=True,  # Verify connections before using
        echo=False,  # Set to True for SQL query debugging
    )
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def test_session_factory(test_engine):
    """Create test session factory."""
    return sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db_session(test_session_factory, test_engine) -> Generator[Session, None, None]:
    """
    Create a database session for testing.
    Each test gets a fresh session with transaction rollback.
    MSSQL-compatible transaction handling.
    """
    # Create connection
    connection = test_engine.connect()
    # Start a transaction - MSSQL supports this
    trans = connection.begin()
    
    # Create session bound to the connection
    # Use autocommit=False to ensure we control transactions
    session = test_session_factory(bind=connection)
    
    try:
        yield session
    finally:
        # Cleanup: rollback all changes, close session, close connection
        # First, rollback the connection transaction (this will also rollback session changes)
        try:
            trans.rollback()
        except Exception:
            pass  # Transaction might already be rolled back or closed
        # Then close the session
        try:
            session.close()
        except Exception:
            pass  # Session might already be closed
        # Finally, close the connection
        try:
            connection.close()
        except Exception:
            pass  # Connection might already be closed


@pytest.fixture(scope="function")
def test_client(db_session):
    """
    Create a test client for API testing.
    Overrides database dependency to use test session.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass  # Session cleanup handled by db_session fixture
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as client:
        yield client
    
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
async def async_client(db_session):
    """
    Create an async test client for API testing.
    Overrides database dependency to use test session.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass  # Session cleanup handled by db_session fixture
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test", follow_redirects=True) as client:
        yield client
    
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_upload_dir(tmp_path):
    """
    Create a temporary directory for file uploads during testing.
    """
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir()
    return str(upload_dir)
