"""
Database fixtures for testing.
"""
import pytest
from sqlalchemy.orm import Session
from domain.models.store import Store
from domain.models.user import User, Role, user_roles_table
from domain.models.category import Category
from domain.models.product import Product
from domain.models.dining_table import DiningTable
from utils.security import get_password_hash
from tests.fixtures.factories import (
    create_store_data,
    create_user_data,
    create_category_data,
    create_product_data,
    create_table_data
)


@pytest.fixture
def test_store(db_session: Session) -> Store:
    """Create a test store."""
    store_data = create_store_data()
    store = Store(**store_data)
    db_session.add(store)
    db_session.commit()
    db_session.refresh(store)
    return store


@pytest.fixture
def test_role_admin(db_session: Session, test_store: Store) -> Role:
    """Create an Admin role."""
    role = Role(
        store_id=test_store.id,
        name="Admin"
    )
    db_session.add(role)
    db_session.commit()
    db_session.refresh(role)
    return role


@pytest.fixture
def test_role_cashier(db_session: Session, test_store: Store) -> Role:
    """Create a Cashier role."""
    role = Role(
        store_id=test_store.id,
        name="Cashier"
    )
    db_session.add(role)
    db_session.commit()
    db_session.refresh(role)
    return role


@pytest.fixture
def test_role_backofhouse(db_session: Session, test_store: Store) -> Role:
    """Create a BackOfHouse role."""
    role = Role(
        store_id=test_store.id,
        name="BackOfHouseStaff"
    )
    db_session.add(role)
    db_session.commit()
    db_session.refresh(role)
    return role


@pytest.fixture
def test_admin_user(db_session: Session, test_store: Store, test_role_admin: Role) -> User:
    """Create a test admin user."""
    user_data = create_user_data(email="admin@test.com", display_name="Test Admin")
    password_hash = get_password_hash(user_data["password"])
    
    user = User(
        store_id=test_store.id,
        email=user_data["email"],
        display_name=user_data["display_name"],
        password_hash=password_hash,
        status=user_data["status"]
    )
    db_session.add(user)
    db_session.flush()
    
    # Assign admin role
    db_session.execute(
        user_roles_table.insert().values(user_id=user.id, role_id=test_role_admin.id)
    )
    
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_cashier_user(db_session: Session, test_store: Store, test_role_cashier: Role) -> User:
    """Create a test cashier user."""
    user_data = create_user_data(email="cashier@test.com", display_name="Test Cashier")
    password_hash = get_password_hash(user_data["password"])
    
    user = User(
        store_id=test_store.id,
        email=user_data["email"],
        display_name=user_data["display_name"],
        password_hash=password_hash,
        status=user_data["status"]
    )
    db_session.add(user)
    db_session.flush()
    
    # Assign cashier role
    db_session.execute(
        user_roles_table.insert().values(user_id=user.id, role_id=test_role_cashier.id)
    )
    
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_category(db_session: Session, test_store: Store) -> Category:
    """Create a test category."""
    category_data = create_category_data()
    category = Category(
        store_id=test_store.id,
        **category_data
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    return category


@pytest.fixture
def test_product(db_session: Session, test_store: Store, test_category: Category) -> Product:
    """Create a test product."""
    product_data = create_product_data()
    product = Product(
        store_id=test_store.id,
        category_id=test_category.id,
        **product_data
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product


@pytest.fixture
def test_table(db_session: Session, test_store: Store) -> DiningTable:
    """Create a test dining table."""
    table_data = create_table_data()
    table = DiningTable(
        store_id=test_store.id,
        **table_data
    )
    db_session.add(table)
    db_session.commit()
    db_session.refresh(table)
    return table
