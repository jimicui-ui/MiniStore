"""
Integration test configuration - uses REAL database connection from .env file.
This conftest.py overrides the SQLite test database with the actual MSSQL database.
"""
import os
import pytest
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from dotenv import load_dotenv

# IMPORTANT: Load REAL database connection from .env file FIRST
# This must happen before any imports that use config.py
# The parent conftest.py may have set DATABASE_URL to SQLite, so we need to override it
env_file = Path(__file__).parent.parent.parent / ".env"

# Remove SQLite DATABASE_URL if it was set by parent conftest
if "DATABASE_URL" in os.environ and "sqlite" in os.environ["DATABASE_URL"].lower():
    print(f"[Integration Test] Removing SQLite DATABASE_URL set by parent conftest")
    del os.environ["DATABASE_URL"]

# Load .env file to get real DATABASE_URL
if env_file.exists():
    load_dotenv(env_file, override=True)
    print(f"[Integration Test] Loaded .env from: {env_file}")
    if "DATABASE_URL" in os.environ:
        db_url = os.environ["DATABASE_URL"]
        if "sqlite" in db_url.lower():
            pytest.fail(
                f"Integration tests must use real database (MSSQL), but .env contains SQLite: {db_url}\n"
                f"Please update DATABASE_URL in {env_file} to point to your MSSQL database."
            )
        print(f"[Integration Test] Using database: {db_url.split('@')[1] if '@' in db_url else 'MSSQL Database'}")
else:
    pytest.fail(
        f"Integration tests require .env file at {env_file}\n"
        f"Please create .env file with DATABASE_URL pointing to your MSSQL database."
    )

# Only set test-specific environment variables that don't affect database connection
os.environ.setdefault("JWT_SECRET_KEY", os.getenv("JWT_SECRET_KEY", "test-secret-key-for-testing-only"))
os.environ.setdefault("API_HOST", "127.0.0.1")
os.environ.setdefault("API_PORT", "8000")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
os.environ.setdefault("CORS_ORIGINS", "http://localhost:3000")
os.environ.setdefault("UPLOAD_DIR", "./uploads")
os.environ.setdefault("MAX_FILE_SIZE_MB", "10")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("DEBUG", "true")
os.environ.setdefault("LOG_LEVEL", "INFO")
os.environ.setdefault("RATE_LIMIT_PER_MINUTE", "60")
os.environ.setdefault("RATE_LIMIT_AUTHENTICATED_PER_MINUTE", "120")

# Import after environment variables are set
from db.base import Base
from api.main import app
from config import settings
from db.session import get_db


@pytest.fixture(scope="function")
def db_session():
    """
    Create a database session using the REAL MSSQL database from .env.
    This connects to the actual database specified in DATABASE_URL.
    """
    # Use the REAL database URL directly from environment (we've already loaded it from .env)
    # Don't use settings.database_url as it may be cached from when SQLite was set
    real_database_url = os.environ.get("DATABASE_URL")
    if not real_database_url or "sqlite" in real_database_url.lower():
        pytest.fail(
            f"Integration tests must use real database (MSSQL), but DATABASE_URL is: {real_database_url}\n"
            f"Please ensure DATABASE_URL in .env points to your MSSQL database."
        )
    
    # Create engine with connection pooling disabled for tests
    engine = create_engine(
        real_database_url,
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=False,  # Set to True for SQL debugging
        connect_args={"timeout": 30} if "mssql" in real_database_url.lower() else {}
    )
    
    # Test connection
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("[Integration Test] Database connection verified OK")
    except Exception as e:
        pytest.fail(f"Failed to connect to database: {e}\nPlease check your DATABASE_URL in .env file.")
    
    # Create session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture(scope="function")
def client(db_session):
    """
    Create a test client for API testing with REAL database dependency override.
    This uses the actual database connection, not SQLite.
    """
    from api.dependencies import get_db
    
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_store(db_session):
    """Create a test store with store hours in the REAL database."""
    from domain.models.store import Store, StoreHours
    from datetime import time
    
    # Check if store already exists
    existing_store = db_session.query(Store).first()
    if existing_store:
        # Use existing store and ensure it has store hours
        store = existing_store
        existing_hours = db_session.query(StoreHours).filter_by(store_id=store.id).count()
        if existing_hours == 0:
            # Create store hours if missing
            for day in range(7):
                store_hour = StoreHours(
                    store_id=store.id,
                    day_of_week=day,
                    open_time=time(0, 0),
                    close_time=time(23, 59),
                    is_closed=False
                )
                db_session.add(store_hour)
            db_session.commit()
        return store
    
    # Create new store if none exists
    store = Store(
        name="Test Store",
        timezone="America/New_York",
        currency="USD",
        tax_rate=0.10,
        is_open=True
    )
    db_session.add(store)
    db_session.commit()
    db_session.refresh(store)
    
    # Create store hours for all days
    for day in range(7):
        store_hour = StoreHours(
            store_id=store.id,
            day_of_week=day,
            open_time=time(0, 0),
            close_time=time(23, 59),
            is_closed=False
        )
        db_session.add(store_hour)
    db_session.commit()
    
    return store


@pytest.fixture
def test_user(db_session, test_store):
    """Create a test user in the REAL database."""
    from domain.models.user import User
    from utils.security import get_password_hash
    
    password = "test123"
    password_hash = get_password_hash(password)
    
    # Check if user already exists
    existing_user = db_session.query(User).filter_by(email="test@example.com").first()
    if existing_user:
        return existing_user
    
    user = User(
        store_id=test_store.id,
        email="test@example.com",
        display_name="Test User",
        password_hash=password_hash,
        status="active"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def admin_user(db_session, test_store):
    """Create an admin test user in the REAL database."""
    from domain.models.user import User, Role
    from utils.security import get_password_hash
    
    # Check if admin role exists
    admin_role = db_session.query(Role).filter_by(name="Admin", store_id=test_store.id).first()
    if not admin_role:
        admin_role = Role(store_id=test_store.id, name="Admin")
        db_session.add(admin_role)
        db_session.commit()
        db_session.refresh(admin_role)
    
    password = "admin123"
    password_hash = get_password_hash(password)
    
    # Check if admin user exists
    existing_user = db_session.query(User).filter_by(email="admin@test.com").first()
    if existing_user:
        # Ensure user has admin role
        if admin_role not in existing_user.roles:
            existing_user.roles.append(admin_role)
            db_session.commit()
        return existing_user
    
    user = User(
        store_id=test_store.id,
        email="admin@test.com",
        display_name="Admin User",
        password_hash=password_hash,
        status="active"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    # Assign admin role
    user.roles.append(admin_role)
    db_session.commit()
    
    return user


@pytest.fixture
def admin_token(client, admin_user, db_session):
    """Get admin authentication token."""
    from utils.security import create_access_token
    
    token = create_access_token(data={"sub": str(admin_user.id), "email": admin_user.email})
    return token


@pytest.fixture
def auth_token(client, test_user):
    """Get regular user authentication token."""
    from utils.security import create_access_token
    
    token = create_access_token(data={"sub": str(test_user.id), "email": test_user.email})
    return token


def create_test_order(db_session, store_id, order_type="dine_in", status="New", total_amount=50.00, **kwargs):
    """Helper function to create a test order with all required fields."""
    from domain.models.order import Order
    from decimal import Decimal
    import random
    
    order_number = f"ORD{random.randint(100000, 999999)}"
    
    order = Order(
        store_id=store_id,
        order_number=order_number,
        source=kwargs.get("source", "cashier"),
        order_type=order_type,
        status=status,
        subtotal_amount=Decimal(str(total_amount)),
        discount_amount=Decimal("0.00"),
        tax_amount=Decimal("0.00"),
        total_amount=Decimal(str(total_amount)),
        **{k: v for k, v in kwargs.items() if k != "source"}
    )
    db_session.add(order)
    db_session.commit()
    db_session.refresh(order)
    return order
