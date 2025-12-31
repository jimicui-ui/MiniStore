"""
Pytest configuration and shared fixtures.
Uses MSSQL database from .env file for all tests.
"""
import os
import pytest
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from dotenv import load_dotenv

# Load DATABASE_URL from .env file FIRST (before any imports that use config.py)
env_file = Path(__file__).parent.parent / ".env"
if env_file.exists():
    load_dotenv(env_file, override=True)
    print(f"[Test] Loaded .env from: {env_file}")
else:
    print(f"[Test] Warning: .env file not found at {env_file}")

# Get DATABASE_URL from environment (should be MSSQL)
TEST_DATABASE_URL = os.environ.get("DATABASE_URL")
if not TEST_DATABASE_URL:
    pytest.fail(
        f"Tests require DATABASE_URL environment variable.\n"
        f"Please create .env file at {env_file} with DATABASE_URL pointing to your MSSQL database.\n"
        f"Example: DATABASE_URL=mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?driver=ODBC+Driver+17+for+SQL+Server"
    )

if "sqlite" in TEST_DATABASE_URL.lower():
    pytest.fail(
        f"Tests must use MSSQL database, but DATABASE_URL is SQLite: {TEST_DATABASE_URL}\n"
        f"Please update DATABASE_URL in {env_file} to point to your MSSQL database."
    )

print(f"[Test] Using database: {TEST_DATABASE_URL.split('@')[1] if '@' in TEST_DATABASE_URL else 'MSSQL Database'}")

# Set other test environment variables
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-for-testing-only")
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

from db.base import Base
from api.main import app
from config import settings


@pytest.fixture(scope="function")
def db_session():
    """Create a test database session using MSSQL."""
    # Create engine with MSSQL-specific connection args
    connect_args = {"timeout": 30} if "mssql" in TEST_DATABASE_URL.lower() else {}
    engine = create_engine(
        TEST_DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=False,  # Set to True for SQL debugging
        connect_args=connect_args
    )
    
    # Test connection
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("[Test] Database connection verified OK")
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
    """Create a test client for API testing with database dependency override."""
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
    """Create a test store with store hours."""
    from domain.models.store import Store, StoreHours
    from datetime import time
    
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
    
    # Create store hours for all days (Monday-Sunday) to ensure store is always open
    for day in range(7):  # 0=Monday, 6=Sunday
        store_hour = StoreHours(
            store_id=store.id,
            day_of_week=day,
            open_time=time(0, 0),  # Open at midnight
            close_time=time(23, 59),  # Close at 11:59 PM
            is_closed=False
        )
        db_session.add(store_hour)
    db_session.commit()
    
    return store


@pytest.fixture
def test_user(db_session, test_store):
    """Create a test user."""
    from domain.models.user import User
    from utils.security import get_password_hash
    
    # Use shorter password to avoid bcrypt 72-byte limit issues
    password = "test123"
    password_hash = get_password_hash(password)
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
    """Create an admin test user."""
    from domain.models.user import User, Role, user_roles_table
    from utils.security import get_password_hash
    
    # Create admin role
    admin_role = Role(store_id=test_store.id, name="Admin")
    db_session.add(admin_role)
    db_session.commit()
    db_session.refresh(admin_role)
    
    # Use shorter password to avoid bcrypt 72-byte limit issues
    password = "admin123"
    password_hash = get_password_hash(password)
    # Create admin user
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
    
    # Assign admin role using relationship
    user.roles.append(admin_role)
    db_session.flush()  # Flush to ensure relationship is established in user_roles_table
    db_session.commit()
    
    # Verify the relationship was established by querying the association table directly
    from domain.models.user import user_roles_table
    from sqlalchemy import select
    result = db_session.execute(
        select(user_roles_table).where(
            user_roles_table.c.user_id == user.id,
            user_roles_table.c.role_id == admin_role.id
        )
    ).first()
    assert result is not None, "User-role relationship should be in database"
    
    # Refresh user and force reload of relationships
    db_session.expire(user)
    db_session.refresh(user)
    # Force load roles by accessing the relationship
    role_list = list(user.roles)
    assert len(role_list) > 0, "Admin role should be assigned"
    assert any(r.name == "Admin" for r in role_list), f"User should have Admin role, but has: {[r.name for r in role_list]}"
    
    return user


@pytest.fixture
def admin_token(client, admin_user, db_session):
    """Get admin authentication token."""
    from utils.security import create_access_token
    from sqlalchemy.orm import joinedload
    from domain.models.user import User
    
    # Ensure roles are loaded by querying user with roles
    # This ensures the roles are properly loaded in the session
    user_with_roles = db_session.query(User).options(
        joinedload(User.roles)
    ).filter(User.id == admin_user.id).first()
    
    # Verify roles are loaded
    if user_with_roles:
        roles_list = list(user_with_roles.roles)
        assert len(roles_list) > 0, "Admin user should have roles"
        assert any(r.name == "Admin" for r in roles_list), f"Admin user should have Admin role, but has: {[r.name for r in roles_list]}"
    
    # Create token directly for testing (user.id as string for JWT compatibility)
    token = create_access_token(data={"sub": str(admin_user.id), "email": admin_user.email})
    return token


@pytest.fixture
def auth_token(client, test_user):
    """Get regular user authentication token."""
    from utils.security import create_access_token
    
    # Create token directly for testing (user.id as string for JWT compatibility)
    token = create_access_token(data={"sub": str(test_user.id), "email": test_user.email})
    return token


def create_test_order(db_session, store_id, order_type="dine_in", status="New", total_amount=50.00, **kwargs):
    """Helper function to create a test order with all required fields."""
    from domain.models.order import Order
    from decimal import Decimal
    import random
    
    # Generate unique order number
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
    db_session.flush()  # Flush to get the ID
    db_session.commit()
    db_session.refresh(order)
    return order

