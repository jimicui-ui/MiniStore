"""
Comprehensive integration tests for all API endpoints.
Tests all endpoints end-to-end to ensure they work correctly.
"""
import pytest
import random
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import datetime, time

from domain.models.user import User, Role
from domain.models.store import Store, StoreHours
from domain.models.product import Product
from domain.models.category import Category
from domain.models.order import Order
from domain.models.payment import Payment
from utils.security import get_password_hash


@pytest.fixture
def admin_user_with_local_email(db_session, test_store):
    """Create admin user with admin@ministore.local email (the actual format used)."""
    # Check if admin role exists first (it may already exist in the real database)
    admin_role = db_session.query(Role).filter_by(name="Admin", store_id=test_store.id).first()
    if not admin_role:
        admin_role = Role(store_id=test_store.id, name="Admin")
        db_session.add(admin_role)
        db_session.commit()
        db_session.refresh(admin_role)
    
    # Check if user already exists
    existing_user = db_session.query(User).filter_by(email="admin@ministore.local", store_id=test_store.id).first()
    if existing_user:
        # Ensure user has admin role
        if admin_role not in existing_user.roles:
            existing_user.roles.append(admin_role)
            db_session.commit()
        return existing_user
    
    # Create admin user with the actual email format
    password = "admin123"
    password_hash = get_password_hash(password)
    user = User(
        store_id=test_store.id,
        email="admin@ministore.local",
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
def admin_token_from_login(client, admin_user_with_local_email):
    """Get admin token by actually logging in (tests the real login flow)."""
    response = client.post("/api/v1/auth/login", json={
        "email": "admin@ministore.local",
        "password": "admin123"
    })
    assert response.status_code == 200, f"Login failed: {response.text}"
    data = response.json()
    assert "access_token" in data
    return data["access_token"]


class TestAuthenticationEndpoints:
    """Test all authentication endpoints."""
    
    def test_login_with_local_email(self, client, admin_user_with_local_email):
        """Test login with admin@ministore.local email format."""
        response = client.post("/api/v1/auth/login", json={
            "email": "admin@ministore.local",
            "password": "admin123"
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
        assert data["user"]["email"] == "admin@ministore.local"
        assert "Admin" in data["user"]["roles"]
    
    def test_login_invalid_email(self, client):
        """Test login with invalid email."""
        response = client.post("/api/v1/auth/login", json={
            "email": "invalid@example.com",
            "password": "wrongpassword"
        })
        assert response.status_code == 401
    
    def test_login_invalid_password(self, client, admin_user_with_local_email):
        """Test login with wrong password."""
        response = client.post("/api/v1/auth/login", json={
            "email": "admin@ministore.local",
            "password": "wrongpassword"
        })
        assert response.status_code == 401
    
    def test_get_me_endpoint(self, client, admin_token_from_login):
        """Test getting current user info."""
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "admin@ministore.local"
        assert "roles" in data
    
    def test_get_me_requires_auth(self, client):
        """Test that /me requires authentication."""
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 401
    
    def test_refresh_token(self, client, admin_user_with_local_email):
        """Test token refresh."""
        # Login first
        login_response = client.post("/api/v1/auth/login", json={
            "email": "admin@ministore.local",
            "password": "admin123"
        })
        assert login_response.status_code == 200
        refresh_token = login_response.json()["refresh_token"]
        
        # Refresh token
        response = client.post("/api/v1/auth/refresh", json={
            "refresh_token": refresh_token
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
    
    def test_refresh_token_invalid(self, client):
        """Test refresh with invalid token."""
        response = client.post("/api/v1/auth/refresh", json={
            "refresh_token": "invalid_token"
        })
        assert response.status_code == 401
    
    def test_logout(self, client, admin_token_from_login):
        """Test logout endpoint."""
        response = client.post(
            "/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
    
    def test_get_user_roles(self, client, admin_token_from_login):
        """Test getting user roles."""
        response = client.get(
            "/api/v1/auth/roles",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "roles" in data
        assert isinstance(data["roles"], list)


class TestStoreEndpoints:
    """Test store management endpoints."""
    
    def test_get_store(self, client, admin_token_from_login, test_store):
        """Test getting store information."""
        response = client.get(
            f"/api/v1/stores/{test_store.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_store.id
        assert "name" in data
    
    def test_update_store(self, client, admin_token_from_login, test_store):
        """Test updating store."""
        response = client.put(
            f"/api/v1/stores/{test_store.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={"name": "Updated Store Name"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Store Name"
    
    def test_get_store_hours(self, client, admin_token_from_login, test_store):
        """Test getting store hours."""
        response = client.get(
            f"/api/v1/stores/{test_store.id}/hours",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_store_is_open(self, client, admin_token_from_login, test_store):
        """Test checking if store is open."""
        response = client.get(
            f"/api/v1/stores/{test_store.id}/is-open",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "is_open" in data


@pytest.fixture
def test_category(db_session, test_store):
    """Create a test category."""
    category = Category(
        store_id=test_store.id,
        name="Test Category",
        is_active=True
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    return category


class TestCategoryEndpoints:
    """Test category management endpoints."""
    
    def test_list_categories(self, client, admin_token_from_login, test_store, test_category):
        """Test listing categories."""
        response = client.get(
            f"/api/v1/categories/?store_id={test_store.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
    
    def test_get_category(self, client, admin_token_from_login, test_category):
        """Test getting a category."""
        response = client.get(
            f"/api/v1/categories/{test_category.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_category.id
    
    def test_create_category(self, client, admin_token_from_login, test_store):
        """Test creating a category."""
        response = client.post(
            "/api/v1/categories/",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={
                "store_id": test_store.id,
                "name": "New Category",
                "is_active": True
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New Category"
    
    def test_update_category(self, client, admin_token_from_login, test_category):
        """Test updating a category."""
        response = client.put(
            f"/api/v1/categories/{test_category.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={"name": "Updated Category"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Category"
    
    def test_delete_category(self, client, admin_token_from_login, test_category):
        """Test deleting a category."""
        response = client.delete(
            f"/api/v1/categories/{test_category.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 204


@pytest.fixture
def test_category_for_product(db_session, test_store):
    """Create a category for products."""
    category = Category(
        store_id=test_store.id,
        name="Product Category",
        is_active=True
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    return category


@pytest.fixture
def test_product(db_session, test_store, test_category_for_product):
    """Create a test product."""
    product = Product(
        store_id=test_store.id,
        category_id=test_category_for_product.id,
        name="Test Product",
        description="Test Description",
        base_price=Decimal("10.99"),
        is_active=True,
        image_url="https://example.com/product.jpg"
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product


class TestProductEndpoints:
    """Test product management endpoints."""
    
    def test_list_products(self, client, admin_token_from_login, test_store, test_product):
        """Test listing products."""
        response = client.get(
            f"/api/v1/products/?store_id={test_store.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or isinstance(data, list)
    
    def test_get_product(self, client, admin_token_from_login, test_product):
        """Test getting a product."""
        response = client.get(
            f"/api/v1/products/{test_product.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_product.id
    
    def test_create_product(self, client, admin_token_from_login, test_store, test_category_for_product):
        """Test creating a product."""
        response = client.post(
            "/api/v1/products/",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={
                "store_id": test_store.id,
                "category_id": test_category_for_product.id,
                "name": "New Product",
                "description": "New Description",
                "base_price": 15.99,
                "is_active": True,
                "image_url": "https://example.com/new-product.jpg"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New Product"
    
    def test_update_product(self, client, admin_token_from_login, test_product):
        """Test updating a product."""
        response = client.put(
            f"/api/v1/products/{test_product.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={"name": "Updated Product"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Product"
    
    def test_delete_product(self, client, admin_token_from_login, test_product):
        """Test deleting a product."""
        response = client.delete(
            f"/api/v1/products/{test_product.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 204


@pytest.fixture
def test_order(db_session, test_store):
    """Create a test order."""
    # Generate unique order number to avoid duplicate key violations
    order_number = f"ORD{random.randint(100000, 999999)}"
    order = Order(
        store_id=test_store.id,
        order_number=order_number,
        source="cashier",
        order_type="dine-in",
        status="New",
        subtotal_amount=Decimal("50.00"),
        discount_amount=Decimal("0.00"),
        tax_amount=Decimal("5.00"),
        total_amount=Decimal("55.00")
    )
    db_session.add(order)
    db_session.commit()
    db_session.refresh(order)
    return order


class TestOrderEndpoints:
    """Test order management endpoints."""
    
    def test_list_orders(self, client, admin_token_from_login, test_store, test_order):
        """Test listing orders."""
        response = client.get(
            f"/api/v1/orders/?store_id={test_store.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or isinstance(data, list)
    
    def test_get_order(self, client, admin_token_from_login, test_order):
        """Test getting an order."""
        response = client.get(
            f"/api/v1/orders/{test_order.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_order.id
    
    def test_create_order(self, client, admin_token_from_login, test_store, test_category_for_product, test_product):
        """Test creating an order."""
        response = client.post(
            "/api/v1/orders/",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={
                "store_id": test_store.id,
                "order_type": "walk-in",
                "items": [
                    {
                        "product_id": test_product.id,
                        "quantity": 2
                    }
                ]
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["order_type"] in ["walk-in", "walk_in"]
    
    def test_update_order_status(self, client, admin_token_from_login, test_order):
        """Test updating order status."""
        response = client.put(
            f"/api/v1/orders/{test_order.id}/status",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={"status": "Preparing"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "Preparing"


@pytest.fixture
def test_order_for_payment(db_session, test_store):
    """Create an order for payment testing."""
    # Generate unique order number to avoid duplicate key violations
    order_number = f"ORD{random.randint(100000, 999999)}"
    order = Order(
        store_id=test_store.id,
        order_number=order_number,
        source="cashier",
        order_type="dine-in",
        status="Pending for Bill",
        subtotal_amount=Decimal("100.00"),
        discount_amount=Decimal("0.00"),
        tax_amount=Decimal("10.00"),
        total_amount=Decimal("110.00")
    )
    db_session.add(order)
    db_session.commit()
    db_session.refresh(order)
    return order


class TestPaymentEndpoints:
    """Test payment endpoints."""
    
    def test_create_payment(self, client, admin_token_from_login, test_order_for_payment):
        """Test creating a payment."""
        response = client.post(
            "/api/v1/payments/",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={
                "order_id": test_order_for_payment.id,
                "method": "cash",
                "amount": 110.00
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["method"] == "cash"
    
    def test_get_order_payments(self, client, admin_token_from_login, test_order_for_payment):
        """Test getting payments for an order."""
        # First create a payment
        payment_response = client.post(
            "/api/v1/payments/",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={
                "order_id": test_order_for_payment.id,
                "method": "cash",
                "amount": 110.00
            }
        )
        assert payment_response.status_code == 201
        
        # Then get payments
        response = client.get(
            f"/api/v1/payments/orders/{test_order_for_payment.id}/payments",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestUserEndpoints:
    """Test user management endpoints."""
    
    def test_list_users(self, client, admin_token_from_login, test_store):
        """Test listing users."""
        response = client.get(
            f"/api/v1/users/?store_id={test_store.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "data" in data or isinstance(data, list)
    
    def test_create_user(self, client, admin_token_from_login, test_store):
        """Test creating a user."""
        response = client.post(
            "/api/v1/users/",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={
                "store_id": test_store.id,
                "email": "newuser@test.com",
                "display_name": "New User",
                "password": "password123",
                "status": "active"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@test.com"
    
    def test_get_user(self, client, admin_token_from_login, admin_user_with_local_email):
        """Test getting a user."""
        response = client.get(
            f"/api/v1/users/{admin_user_with_local_email.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == admin_user_with_local_email.id


class TestInventoryEndpoints:
    """Test inventory management endpoints."""
    
    def test_list_inventory_items(self, client, admin_token_from_login, test_store):
        """Test listing inventory items."""
        response = client.get(
            f"/api/v1/inventory/items?store_id={test_store.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestTableEndpoints:
    """Test table management endpoints."""
    
    def test_list_tables(self, client, admin_token_from_login, test_store):
        """Test listing tables."""
        response = client.get(
            f"/api/v1/stores/{test_store.id}/tables",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestDiscountEndpoints:
    """Test discount endpoints."""
    
    def test_list_discounts(self, client, admin_token_from_login, test_store):
        """Test listing discounts."""
        response = client.get(
            f"/api/v1/discounts?store_id={test_store.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_create_discount(self, client, admin_token_from_login, test_store):
        """Test creating a discount."""
        response = client.post(
            "/api/v1/discounts/",
            headers={"Authorization": f"Bearer {admin_token_from_login}"},
            json={
                "store_id": test_store.id,
                "name": "Test Discount",
                "type": "percent",
                "value": 10.0,
                "is_active": True
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Discount"


class TestUILabelEndpoints:
    """Test UI label endpoints."""
    
    def test_list_ui_labels(self, client, admin_token_from_login, test_store):
        """Test listing UI labels."""
        response = client.get(
            f"/api/v1/stores/{test_store.id}/ui-labels",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestReportEndpoints:
    """Test reporting endpoints."""
    
    def test_get_orders_summary(self, client, admin_token_from_login, test_store):
        """Test getting orders summary report."""
        response = client.get(
            f"/api/v1/reports/orders/summary?store_id={test_store.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "total_orders" in data or "summary" in data or isinstance(data, dict)
    
    def test_get_sales_report(self, client, admin_token_from_login, test_store):
        """Test getting sales report."""
        response = client.get(
            f"/api/v1/reports/sales?store_id={test_store.id}",
            headers={"Authorization": f"Bearer {admin_token_from_login}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)


class TestHealthEndpoints:
    """Test health and root endpoints."""
    
    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

