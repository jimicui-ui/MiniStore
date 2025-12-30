"""
Pytest configuration and shared fixtures.
"""
import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

# Set test environment variables before importing app
os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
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


# Test database URL (use in-memory SQLite for testing)
TEST_DATABASE_URL = "sqlite:///./test.db"


@pytest.fixture(scope="function")
def db_session():
    """Create a test database session."""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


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
    db_session.commit()
    
    return user


@pytest.fixture
def admin_token(client, admin_user, db_session):
    """Get admin authentication token."""
    from utils.security import create_access_token
    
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
    db_session.commit()
    db_session.refresh(order)
    return order

