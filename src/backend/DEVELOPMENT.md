# MiniStore Backend Development Guide

## Table of Contents
1. [Overview](#overview)
2. [Project Structure](#project-structure)
3. [Prerequisites](#prerequisites)
4. [Initial Setup](#initial-setup)
5. [Development Workflow](#development-workflow)
6. [Code Organization](#code-organization)
7. [Database Management](#database-management)
8. [API Development](#api-development)
9. [Testing](#testing)
10. [Configuration](#configuration)
11. [Common Tasks](#common-tasks)
12. [Business Logic & Rules](#business-logic--rules)
13. [Additional Configuration Details](#additional-configuration-details)
14. [Best Practices](#best-practices)
15. [Troubleshooting](#troubleshooting)

---

## Overview

The MiniStore backend is a Python-based REST API service built with **FastAPI**, designed to support multiple portals (Admin, Cashier, Inventory) and provide a robust, scalable foundation for retail ordering operations.

### Key Technologies
- **Framework**: FastAPI (Python 3.10+)
- **ORM**: SQLAlchemy
- **Database Migrations**: Alembic
- **Database**: Microsoft SQL Server (MSSQL) or MySQL
- **Validation**: Pydantic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: passlib (bcrypt)
- **Testing**: pytest, coverage.py
- **File Uploads**: python-multipart
- **PDF Generation**: weasyprint or reportlab
- **Templates**: Jinja2

### Architecture Principles
- **API-First**: All functionality exposed via REST APIs
- **Multi-Store Ready**: Designed to support multiple stores from day one
- **Dual Database Support**: Compatible with both MSSQL and MySQL
- **Comprehensive Testing**: 100% API coverage, >95% unit test coverage
- **Type Safety**: Leverage Python type hints and Pydantic validation

---

## Project Structure

```
src/backend/
├── api/                    # FastAPI application and routes
│   ├── __init__.py
│   ├── main.py            # FastAPI app entry point
│   ├── dependencies.py    # Dependency injection (DB sessions, auth)
│   ├── middleware.py      # CORS, error handling, rate limiting
│   ├── routes/           # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py       # Authentication endpoints
│   │   ├── stores.py     # Store management
│   │   ├── products.py   # Product catalog
│   │   ├── orders.py     # Order management
│   │   ├── payments.py   # Payment processing
│   │   ├── fulfillment.py # Inventory/fulfillment
│   │   └── ...
│   └── schemas/          # Pydantic request/response models
│       ├── __init__.py
│       ├── auth.py
│       ├── stores.py
│       ├── products.py
│       ├── orders.py
│       └── ...
├── domain/                # Business logic and domain models
│   ├── __init__.py
│   ├── models/           # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── store.py
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── order.py
│   │   └── ...
│   ├── services/         # Business logic services
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── order_service.py
│   │   ├── discount_service.py
│   │   ├── receipt_service.py
│   │   └── ...
│   └── exceptions.py     # Custom exceptions
├── db/                    # Database layer
│   ├── __init__.py
│   ├── session.py        # Database session management
│   ├── base.py           # Base model class
│   └── migrations/       # Alembic migrations
│       ├── versions/
│       ├── env.py
│       └── alembic.ini
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── security.py       # Password hashing, JWT
│   ├── file_upload.py    # File upload handling
│   ├── receipt_generator.py # Receipt generation
│   └── ...
├── config.py             # Configuration management
├── requirements.txt       # Python dependencies
├── .env.example          # Example environment variables
├── alembic.ini           # Alembic configuration
└── DEVELOPMENT.md        # This file
```

---

## Prerequisites

### Required Software
- **Python**: 3.10 or higher (3.11+ recommended)
- **Database**: 
  - Microsoft SQL Server (for development: `localhost:1433`)
  - OR MySQL 8.0+
- **ODBC Driver**: For MSSQL, install "ODBC Driver 17 for SQL Server" (or later)
- **Git**: For version control
- **Virtual Environment**: Python `venv` (built-in)

### Optional Tools
- **Postman** or **Insomnia**: For API testing
- **Database Client**: SQL Server Management Studio (SSMS) or Azure Data Studio for MSSQL
- **VS Code** or **PyCharm**: Recommended IDE

---

## Initial Setup

### 1. Clone Repository
```bash
cd src/backend
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Key Dependencies (from requirements.txt):**
- `fastapi` - Web framework
- `uvicorn[standard]` - ASGI server
- `sqlalchemy` - ORM
- `alembic` - Database migrations
- `pydantic` - Data validation
- `python-jose[cryptography]` - JWT authentication
- `passlib[bcrypt]` - Password hashing
- `python-multipart` - File uploads
- `weasyprint` or `reportlab` - PDF generation
- `jinja2` - Template engine
- `pytest` - Testing framework
- `pytest-cov` - Coverage reporting
- `httpx` - HTTP client for testing
- `python-dotenv` - Environment variable loading
- `pyodbc` - MSSQL driver (for MSSQL)
- `pymysql` or `mysqlclient` - MySQL driver (for MySQL)

### 4. Configure Environment Variables
```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
# See Configuration section for details
```

### 5. Database Setup

#### Create Database (MSSQL)
```sql
-- Connect to SQL Server as sa
CREATE DATABASE MiniStore;
GO
```

#### Create Database (MySQL)
```sql
CREATE DATABASE MiniStore CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 6. Run Database Migrations
```bash
# Initialize Alembic (if not already done)
alembic init migrations

# Create initial migration
alembic revision --autogenerate -m "Initial schema"

# Apply migrations
alembic upgrade head
```

### 7. Seed Initial Data
```bash
# Run seed script to create default store, roles, and admin user
# Script location: src/backend/db/scripts/seed_data.py (or similar)
python db/scripts/seed_data.py
```

**Seed Data Created:**
1. **Default Store**: "My Store" with basic settings (timezone, currency, tax_rate=0.00)
2. **Default Roles**: Admin, Cashier, Inventory Staff
3. **Default Admin User**: 
   - Email: `admin@ministore.local`
   - Password: `admin123`
   - **⚠️ Change password immediately after first login**
4. **Default Store Hours**: Monday-Friday 9:00-17:00, Saturday 10:00-16:00, Sunday closed

**Note**: Seed scripts should be idempotent (safe to run multiple times - check if data exists before creating).

### 8. Start Development Server
```bash
# Run FastAPI development server
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# Or use the run script
python -m api.main
```

The API will be available at: `http://localhost:8000`
API documentation: `http://localhost:8000/docs` (Swagger UI)

---

## Development Workflow

### 1. Create a Feature Branch
```bash
git checkout -b feature/your-feature-name
```

### 2. Make Changes
- Follow code organization guidelines
- Write tests for new functionality
- Update API documentation if needed

### 3. Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/unit/test_order_service.py
```

### 4. Check Code Quality
```bash
# Linting (if configured)
flake8 .
black . --check
mypy .
```

### 5. Commit Changes
```bash
git add .
git commit -m "feat: add order cancellation endpoint"
```

### 6. Push and Create Pull Request
```bash
git push origin feature/your-feature-name
```

---

## Code Organization

### API Routes (`api/routes/`)
- Each route file handles one resource domain (e.g., `orders.py`, `products.py`)
- Routes should be thin - delegate business logic to services
- Use dependency injection for database sessions and authentication

**Example:**
```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from api.dependencies import get_db, get_current_user
from api.schemas.orders import OrderCreate, OrderResponse
from domain.services.order_service import OrderService

router = APIRouter(prefix="/api/v1/orders", tags=["orders"])

@router.post("/", response_model=OrderResponse, status_code=201)
async def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create a new order."""
    service = OrderService(db)
    order = service.create_order(order_data, current_user.id)
    return order
```

### Domain Models (`domain/models/`)
- SQLAlchemy ORM models representing database tables
- Define relationships and constraints
- Keep models focused on data structure

**Example:**
```python
from sqlalchemy import Column, Integer, String, ForeignKey, Decimal, DateTime
from sqlalchemy.orm import relationship
from db.base import Base

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id"), nullable=False)
    order_number = Column(String(50), unique=True, nullable=False, index=True)
    status = Column(String(20), nullable=False, default="New")
    total_amount = Column(Decimal(10, 2), nullable=False)
    created_at = Column(DateTime, nullable=False)
    
    # Relationships
    store = relationship("Store", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")
```

### Domain Services (`domain/services/`)
- Business logic and orchestration
- No direct database access - use repositories or session
- Handle validation, calculations, and business rules

**Example:**
```python
from sqlalchemy.orm import Session
from domain.models.order import Order
from domain.exceptions import ValidationError

class OrderService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_order(self, order_data: OrderCreate, user_id: int) -> Order:
        """Create a new order with business logic validation."""
        # Validate store hours
        if not self._is_store_open(order_data.store_id):
            raise ValidationError("Store is currently closed")
        
        # Validate discounts
        if order_data.discount_id:
            self._validate_discount(order_data.discount_id)
        
        # Calculate totals
        totals = self._calculate_totals(order_data.items)
        
        # Create order
        order = Order(
            store_id=order_data.store_id,
            order_number=self._generate_order_number(),
            status="New",
            **totals
        )
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return order
```

### Schemas (`api/schemas/`)
- Pydantic models for request/response validation
- Separate models for create, update, and response
- Use validators for complex validation

**Example:**
```python
from pydantic import BaseModel, validator
from datetime import datetime
from decimal import Decimal

class OrderCreate(BaseModel):
    store_id: int
    items: list[OrderItemCreate]
    discount_id: int | None = None
    customer_email: str | None = None
    
    @validator('items')
    def validate_items(cls, v):
        if not v:
            raise ValueError('Order must have at least one item')
        return v

class OrderResponse(BaseModel):
    id: int
    order_number: str
    status: str
    total_amount: Decimal
    created_at: datetime
    
    class Config:
        from_attributes = True
```

---

## Database Management

### Creating Migrations

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "Add order status field"

# Create empty migration (for data migrations)
alembic revision -m "Seed default roles"
```

### Applying Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Apply specific migration
alembic upgrade <revision_id>

# Rollback one migration
alembic downgrade -1

# Rollback to specific revision
alembic downgrade <revision_id>
```

### Migration Best Practices
- Always review auto-generated migrations before applying
- Test migrations on development database first
- Never edit existing migrations that have been applied to production
- Use data migrations for seed data or data transformations
- Keep migrations small and focused

### Database Connection

**Development (MSSQL):**
```
Server: localhost:1433
Database: MiniStore
Username: sa
Password: Admin123
```

**Connection String:**
```
mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?driver=ODBC+Driver+17+for+SQL+Server
```

---

## API Development

### API Versioning
All APIs are versioned: `/api/v1/...`

### Important Notes

**Cart Management (Standard):**
- Cart is **frontend-only** (browser session/memory)
- No backend cart persistence required
- Customer portal submits entire cart as single order request
- Cashier portal can create order with all items at once or incrementally

### Response Format
All APIs follow standardized response formats (see `requirement.api.summary.md`):

**Success Response (Single Resource):**
```json
{
  "data": {
    "id": 1,
    "name": "Product Name",
    ...
  }
}
```

**Success Response (List):**
```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 100,
    "total_pages": 5,
    "has_next": true,
    "has_prev": false
  }
}
```

**Error Response:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "details": {
      "field_name": ["Error message"]
    }
  }
}
```

### Pagination
All list endpoints support pagination:
- `page` (default: 1)
- `limit` (default: 20, max: 100)
- `offset` (optional, alternative to page)

### Authentication
- JWT token-based authentication
- Include token in `Authorization` header: `Bearer <token>`
- Access tokens expire after 30 minutes (configurable)
- Use refresh tokens for token renewal

### Error Handling
- Use appropriate HTTP status codes
- Return consistent error response format
- Log errors with context
- Never expose sensitive information in error messages

---

## Testing

### Test Structure
```
tests/
├── unit/              # Unit tests (domain logic, services)
├── integration/       # Integration tests (database, external services)
└── api/              # API endpoint tests
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html --cov-report=term

# Run specific test file
pytest tests/api/test_orders.py

# Run specific test
pytest tests/api/test_orders.py::test_create_order

# Run with verbose output
pytest -v

# Run with print statements
pytest -s
```

### Test Requirements
- **API Coverage**: 100% of all API endpoints
- **Unit Test Coverage**: >95% code coverage
- **Build-time Reporting**: Coverage reports generated during CI/CD

### Writing Tests

**Example API Test:**
```python
import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_create_order():
    # Login first
    response = client.post("/api/v1/auth/login", json={
        "email": "cashier@test.com",
        "password": "password123"
    })
    token = response.json()["data"]["access_token"]
    
    # Create order
    headers = {"Authorization": f"Bearer {token}"}
    order_data = {
        "store_id": 1,
        "items": [
            {"product_id": 1, "quantity": 2}
        ]
    }
    response = client.post("/api/v1/orders", json=order_data, headers=headers)
    
    assert response.status_code == 201
    assert "order_number" in response.json()["data"]
```

**Example Unit Test:**
```python
import pytest
from domain.services.order_service import OrderService
from domain.exceptions import ValidationError

def test_order_service_calculate_totals():
    service = OrderService(db=None)  # Mock DB
    items = [
        {"product_id": 1, "quantity": 2, "price": 10.00},
        {"product_id": 2, "quantity": 1, "price": 5.00}
    ]
    totals = service._calculate_totals(items)
    
    assert totals["subtotal_amount"] == 25.00
    assert totals["tax_amount"] == 2.50  # Assuming 10% tax
    assert totals["total_amount"] == 27.50
```

---

## Configuration

### Environment Variables

Create a `.env` file in `src/backend/`:

```env
# Database
DATABASE_URL=mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?driver=ODBC+Driver+17+for+SQL+Server
DB_TYPE=mssql

# API
API_HOST=0.0.0.0
API_PORT=8000
API_BASE_URL=http://localhost:8000

# Security
JWT_SECRET_KEY=your-super-secret-key-change-in-production-min-32-chars
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# File Storage
UPLOAD_DIR=./uploads
MAX_FILE_SIZE_MB=5

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:3001,http://localhost:3002,http://localhost:3003

# Environment
ENVIRONMENT=development
DEBUG=True

# Logging
LOG_LEVEL=DEBUG

# Rate Limiting
RATE_LIMIT_PER_MINUTE=100
```

### Loading Configuration

```python
# config.py
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    database_url: str
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    jwt_secret_key: str
    access_token_expire_minutes: int = 30
    cors_origins: List[str] = []
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
```

---

## Common Tasks

### Adding a New API Endpoint

1. **Create Schema** (`api/schemas/`)
```python
# api/schemas/discounts.py
class DiscountCreate(BaseModel):
    name: str
    type: str
    value: float
```

2. **Create Service** (`domain/services/`)
```python
# domain/services/discount_service.py
class DiscountService:
    def create_discount(self, data: DiscountCreate) -> Discount:
        ...
```

3. **Create Route** (`api/routes/`)
```python
# api/routes/discounts.py
@router.post("/", response_model=DiscountResponse)
async def create_discount(
    data: DiscountCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = DiscountService(db)
    return service.create_discount(data)
```

4. **Register Route** (`api/main.py`)
```python
from api.routes import discounts
app.include_router(discounts.router)
```

5. **Write Tests** (`tests/api/`)
```python
def test_create_discount():
    ...
```

### Adding a New Database Table

1. **Create Model** (`domain/models/`)
```python
class NewTable(Base):
    __tablename__ = "new_table"
    id = Column(Integer, primary_key=True)
    ...
```

2. **Create Migration**
```bash
alembic revision --autogenerate -m "Add new_table"
```

3. **Review and Apply Migration**
```bash
# Review generated migration
# Edit if needed
alembic upgrade head
```

### Generating Order Numbers

Order numbers follow format: `ORD-yyyy-MM-dd-HH-mm-ss-XX`

```python
from datetime import datetime
import random

def generate_order_number(store_timezone: str) -> str:
    """Generate unique order number."""
    now = datetime.now(timezone(store_timezone))
    timestamp = now.strftime("%Y-%m-%d-%H-%M-%S")
    random_suffix = f"{random.randint(0, 99):02d}"
    return f"ORD-{timestamp}-{random_suffix}"
```

### File Upload Handling

**File Requirements:**
- **Supported Formats**: JPEG, PNG, WebP
- **Size Limits**: 
  - Product images: Max 2MB per file
  - Branding assets (icon/logo/background): Max 5MB per file
- **Storage**: Local filesystem in `uploads/` directory
- **File Naming**: Use UUID or timestamp-based filenames to avoid conflicts

**Implementation:**
```python
from fastapi import UploadFile, File, HTTPException
from utils.file_upload import save_uploaded_file
import uuid

@router.post("/products/{product_id}/image")
async def upload_product_image(
    product_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(400, "File must be JPEG, PNG, or WebP")
    
    # Validate file size (2MB for products)
    file_size = 0
    content = await file.read()
    file_size = len(content)
    if file_size > 2 * 1024 * 1024:  # 2MB
        raise HTTPException(400, "File size exceeds 2MB limit")
    
    # Generate unique filename
    file_ext = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    filename = f"{uuid.uuid4()}.{file_ext}"
    
    # Save file
    file_url = save_uploaded_file(content, filename, "products")
    
    # Update product
    product = db.query(Product).filter(Product.id == product_id).first()
    product.image_url = file_url
    db.commit()
    
    return {"image_url": file_url}
```

### File Serving

Files are served via dedicated endpoint: `GET /api/v1/files/{type}/{filename}`

**File Types:**
- `products` - Product images
- `branding/icon` - Store icons
- `branding/logo` - Store logos
- `branding/background` - Background images

**Storage Structure:**
```
uploads/
├── products/
├── branding/
│   ├── icon/
│   ├── logo/
│   └── background/
```

---

## Business Logic & Rules

This section covers critical business rules that must be implemented correctly.

### Order Lifecycle & Status Transitions

**Order Statuses:**
- `New` - Order created, not yet started
- `Preparing` - At least one item is being prepared
- `Pending for Bill` - All items are ready for pickup, waiting for payment
- `Paid` - Payment has been processed
- `Completed` - Picked up / fulfilled
- `Cancelled` - Cancelled before completion

**Item-Level Statuses:**
- `pending` - Item not yet started
- `start_making` - Item preparation has started
- `item_done` - Item preparation is complete
- `ready_for_pickup` - Item is ready for customer pickup

**Auto-Update Rules:**
- When ALL items reach `ready_for_pickup` → Order status → `Pending for Bill`
- When payment is recorded → Order status → `Paid`
- When items added to `Pending for Bill` order → Order status → `Preparing`

**Order Modification Rules:**
- Orders can be modified (add/remove items) when status is: `New`, `Preparing`, or `Pending for Bill`
- Orders CANNOT be modified when status is: `Paid`, `Completed`, or `Cancelled`
- Adding items to `Pending for Bill` order automatically changes status back to `Preparing`

**Implementation Example:**
```python
def update_order_status(order: Order, db: Session):
    """Auto-update order status based on item statuses."""
    items = order.items
    all_ready = all(item.status == "ready_for_pickup" for item in items)
    
    if all_ready and order.status != "Paid":
        order.status = "Pending for Bill"
        db.commit()
```

### Order Types and Validation

**Order Types Supported:**
- **dine-in**: `table_id` is required (must reference existing table), `customer_email` is optional
- **takeaway**: `customer_email` is required, `table_id` is NULL
- **walk-in**: Both `table_id` and `customer_email` are NULL (counter purchase, immediate pickup)
- **pickup**: Similar to walk-in, but may have `customer_email` or `customer_phone` for notification

**Validation Rules:**
1. For **dine-in** orders:
   - `table_id` must be provided and must reference an existing `dining_tables.id`
   - `customer_email` is optional
   - Validate that table exists and is active
2. For **takeaway** orders:
   - `customer_email` is required (must be valid email format)
   - `table_id` must be NULL
3. For **walk-in** orders:
   - Both `table_id` and `customer_email` must be NULL
   - Order is linked only to store

**Implementation Example:**
```python
def validate_order_type(order_data: OrderCreate, db: Session):
    """Validate order type and required fields."""
    order_type = order_data.order_type
    
    if order_type == "dine-in":
        if not order_data.table_id:
            raise ValidationError("table_id is required for dine-in orders")
        # Validate table exists
        table = db.query(DiningTable).filter(
            DiningTable.id == order_data.table_id,
            DiningTable.store_id == order_data.store_id,
            DiningTable.is_active == True
        ).first()
        if not table:
            raise ValidationError("Table not found or inactive")
    
    elif order_type == "takeaway":
        if not order_data.customer_email:
            raise ValidationError("customer_email is required for takeaway orders")
        # Validate email format
        if not is_valid_email(order_data.customer_email):
            raise ValidationError("Invalid email format")
        if order_data.table_id:
            raise ValidationError("table_id must be NULL for takeaway orders")
    
    elif order_type == "walk-in":
        if order_data.table_id or order_data.customer_email:
            raise ValidationError("Both table_id and customer_email must be NULL for walk-in orders")
```

### Order Source Field

**Purpose:**
The `source` field on the `orders` table tracks whether the order was created by a customer (via Customer Portal) or by a cashier (via Cashier Portal).

**Values:**
- `customer` - Order created by customer through Customer Portal
- `cashier` - Order created by cashier through Cashier Portal

**Setting the Source:**
- When order is created via `POST /api/v1/orders`:
  - If authenticated user has role "Customer" or order is from Customer Portal → set `source = "customer"`
  - If authenticated user has role "Cashier" or "Admin" → set `source = "cashier"`
- Default: If source cannot be determined, use `"cashier"` (safer default for in-store operations)

**Implementation Example:**
```python
def determine_order_source(current_user) -> str:
    """Determine order source based on user role."""
    if current_user and hasattr(current_user, 'roles'):
        for role in current_user.roles:
            if role.name == "Customer":
                return "customer"
    # Default to cashier for Admin/Cashier roles or unknown
    return "cashier"
```

### Tax Calculation

**Rules:**
1. Read `stores.tax_rate` for the store
2. If `tax_rate` is 0 or NULL → `tax_amount = 0`
3. If `tax_rate` is set (e.g., 0.10 for 10%) → `tax_amount = (subtotal_amount - discount_amount) * tax_rate`
4. Tax is calculated on **subtotal after discounts**
5. Store tax on both `orders.tax_amount` (order total) and `order_items.line_tax` (per-item, proportional)
6. Round to 2 decimal places (rounding method: half-up recommended)

**Order Total Calculation Formula:**
```
total_amount = subtotal_amount - discount_amount + tax_amount
```

Where:
- `subtotal_amount` = sum of all order items (unit_price * quantity) + option price deltas
- `discount_amount` = discount applied to order (if any)
- `tax_amount` = (subtotal_amount - discount_amount) * tax_rate
- `total_amount` = final amount customer pays

**Implementation Example:**
```python
def calculate_order_totals(items: list, discount_amount: Decimal, tax_rate: Decimal) -> dict:
    """Calculate order totals including tax and final total."""
    # Calculate subtotal
    subtotal = sum(item.line_subtotal for item in items)
    
    # Calculate tax
    taxable_amount = subtotal - discount_amount
    tax = taxable_amount * tax_rate if tax_rate > 0 else Decimal("0.00")
    tax = round(tax, 2)
    
    # Calculate total
    total = subtotal - discount_amount + tax
    
    return {
        "subtotal_amount": subtotal,
        "discount_amount": discount_amount,
        "tax_amount": tax,
        "total_amount": total
    }

def calculate_tax(subtotal: Decimal, discount: Decimal, tax_rate: Decimal) -> Decimal:
    """Calculate tax on subtotal after discounts."""
    if tax_rate == 0:
        return Decimal("0.00")
    
    taxable_amount = subtotal - discount
    tax = taxable_amount * tax_rate
    return round(tax, 2)  # Round to 2 decimal places
```

### Product Options Validation

**Required Options:**
- Product options can be marked as `is_required = true`
- When creating an order item, all required options for that product must be selected
- Validation occurs during order creation (when `POST /api/v1/orders` is called)

**Validation Rules:**
1. For each product in order items:
   - Get all product options where `is_required = true`
   - Check that at least one option value is selected for each required option group
   - If `selection_type = "single"` → exactly one value must be selected
   - If `selection_type = "multi"` → at least `min_select` values must be selected (if `min_select > 0`)
2. If required options are missing → reject order creation with validation error

**Implementation Example:**
```python
def validate_product_options(product_id: int, selected_options: list, db: Session):
    """Validate that all required product options are selected."""
    # Get all required options for product
    required_options = db.query(ProductOption).filter(
        ProductOption.product_id == product_id,
        ProductOption.is_required == True
    ).all()
    
    # Get selected option group IDs
    selected_group_ids = {opt.option_group_id for opt in selected_options}
    
    # Check each required option
    for required_option in required_options:
        if required_option.id not in selected_group_ids:
            raise ValidationError(
                f"Required option '{required_option.name}' must be selected for this product"
            )
        
        # If single selection, check exactly one value selected
        if required_option.selection_type == "single":
            selected_values = [opt for opt in selected_options 
                            if opt.option_group_id == required_option.id]
            if len(selected_values) != 1:
                raise ValidationError(
                    f"Option '{required_option.name}' requires exactly one selection"
                )
        
        # If multi selection, check min_select
        elif required_option.selection_type == "multi":
            if required_option.min_select > 0:
                selected_values = [opt for opt in selected_options 
                                if opt.option_group_id == required_option.id]
                if len(selected_values) < required_option.min_select:
                    raise ValidationError(
                        f"Option '{required_option.name}' requires at least "
                        f"{required_option.min_select} selections"
                    )
```

### Discount Validation & Expiration Handling

**Critical Rules:**
- Discount validity is checked **at order creation time** (when `POST /api/v1/orders` is called)
- Validation must verify:
  1. Discount is active (`is_active = true`)
  2. Discount is within date range (current time >= `start_at` and <= `end_at` if set)
  3. Discount matches product/category scope (if `discount_targets` defined)
  4. Discount value > 0
- If discount expires between cart creation and order submission → **reject discount** and fail order creation
- Once order is created with discount → **lock discount amount** on order (never changes even if discount expires later)

**Implementation Example:**
```python
def validate_discount(discount_id: int, order_items: list, db: Session) -> Discount:
    """Validate discount eligibility at order creation time."""
    discount = db.query(Discount).filter(Discount.id == discount_id).first()
    if not discount:
        raise ValidationError("Discount not found")
    
    # Check active status
    if not discount.is_active:
        raise ValidationError("Discount is not active")
    
    # Check date range
    now = datetime.now()
    if discount.start_at and now < discount.start_at:
        raise ValidationError("Discount has not started yet")
    if discount.end_at and now > discount.end_at:
        raise ValidationError("Discount has expired")
    
    # Check scope (if discount_targets defined)
    if discount.targets:
        # Validate products/categories match
        ...
    
    return discount
```

### Store Hours Validation

**Rules:**
1. Before creating order, check:
   - `stores.is_open` flag (if false, reject order)
   - Current day's `store_hours` (if closed or outside hours, reject order)
2. Use store's local timezone (`stores.timezone`), not server UTC time
3. Admin/Cashier can override by including `ignore_store_hours=true` in order creation request

**Implementation Example:**
```python
from pytz import timezone as tz

def is_store_open(store: Store, ignore_override: bool = False) -> bool:
    """Check if store is currently open."""
    if ignore_override:
        return True
    
    # Check is_open flag
    if not store.is_open:
        return False
    
    # Get current time in store timezone
    store_tz = tz(store.timezone)
    now = datetime.now(store_tz)
    day_of_week = now.weekday()  # 0=Monday, 6=Sunday
    
    # Get store hours for today
    hours = db.query(StoreHours).filter(
        StoreHours.store_id == store.id,
        StoreHours.day_of_week == day_of_week
    ).first()
    
    if not hours or hours.is_closed:
        return False
    
    # Check if current time is within open hours
    current_time = now.time()
    return hours.open_time <= current_time <= hours.close_time
```

### Order Number Generation

**Format:** `ORD-yyyy-MM-dd-HH-mm-ss-XX`
- `ORD-` prefix (fixed)
- `yyyy-MM-dd` date (4-digit year)
- `HH-mm-ss` time (24-hour format, zero-padded)
- `XX` 2-digit random number (00-99)

**Implementation:**
```python
from datetime import datetime
import random
from pytz import timezone as tz

def generate_order_number(store_timezone: str) -> str:
    """Generate unique order number using store's timezone."""
    store_tz = tz(store_timezone)
    now = datetime.now(store_tz)
    timestamp = now.strftime("%Y-%m-%d-%H-%M-%S")
    random_suffix = f"{random.randint(0, 99):02d}"
    return f"ORD-{timestamp}-{random_suffix}"
```

### Multi-Language Support

**Supported Languages:**
- English (`en`) - Default, required
- French (`fr`) - Optional
- Chinese (`zh`) - Optional

**Translation Tables:**
- `category_translations`, `product_translations`, `product_option_translations`, `product_option_value_translations`, `discount_translations`, `ui_label_translations`

**API Behavior:**
- All catalog endpoints accept `?language=en|fr|zh` parameter
- If no language specified → use store's `default_language`
- If translation missing → fall back to default language (English)

**Implementation Example:**
```python
def get_product_with_translation(product_id: int, language: str, db: Session) -> dict:
    """Get product with translation for specified language."""
    product = db.query(Product).filter(Product.id == product_id).first()
    
    # Try to get translation
    translation = db.query(ProductTranslation).filter(
        ProductTranslation.product_id == product_id,
        ProductTranslation.language_code == language
    ).first()
    
    # Fall back to default if translation missing
    if translation:
        return {
            "name": translation.name,
            "description": translation.description or product.description
        }
    else:
        return {
            "name": product.name,
            "description": product.description
        }
```

### Receipt Generation

**Formats:**
- HTML - For browser display
- PDF (Standard) - 8.5" x 11" format
- PDF (Thermal) - Narrow width (2", 3", or 4" based on `stores.receipt_printer_width`)

**Content Required:**
- Store name, address, phone, email
- Order number, date/time
- Order items with quantities, prices, modifiers
- Subtotal, discounts, tax, total
- Payment information
- Customer info (if provided)
- Table number (if dine-in)

**Multi-Language Support:**
- Accept `language` parameter (en, fr, zh)
- Generate receipt content in specified language (if translations available)
- Fall back to default language if translation missing

**Implementation:**
```python
from jinja2 import Template
from weasyprint import HTML

def generate_receipt_pdf(order: Order, language: str = "en", format: str = "standard") -> bytes:
    """Generate receipt PDF."""
    # Get translations for language
    store = order.store
    
    # Load receipt template
    template = load_template("receipt.html")
    
    # Get translated content
    items_data = []
    for item in order.items:
        product_translation = get_product_translation(item.product_id, language)
        items_data.append({
            "name": product_translation.name,
            "quantity": item.quantity,
            "price": item.unit_price,
            "total": item.line_total
        })
    
    # Render template
    html_content = template.render(
        store=store,
        order=order,
        items=items_data,
        language=language
    )
    
    # Generate PDF
    if format == "thermal":
        # Use narrow page size based on receipt_printer_width
        page_size = get_thermal_page_size(store.receipt_printer_width)
        pdf = HTML(string=html_content).write_pdf(page_size=page_size)
    else:
        pdf = HTML(string=html_content).write_pdf()
    
    return pdf
```

### Refund/Void Workflow

**Permissions:**
- Only Admin and Cashier roles can process refunds/voids

**Rules:**
- Full refund: Refund entire payment, set status to `refunded-full`
- Partial refund: Refund portion, set status to `refunded-partial`
- Void: Cancel unpaid payment, set status to `voided`
- `refund_reason` is required (for audit)
- Can only refund paid payments
- Can only void unpaid payments
- Multiple partial refunds allowed (sum cannot exceed original payment amount)
- All refunds/voids must be logged in `audit_logs`

**Implementation Example:**
```python
def process_refund(payment_id: int, amount: Decimal, reason: str, user_id: int, db: Session):
    """Process refund for payment."""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    
    if payment.status != "paid":
        raise ValidationError("Can only refund paid payments")
    
    if amount > payment.amount:
        raise ValidationError("Refund amount cannot exceed payment amount")
    
    # Update payment
    payment.status = "refunded-full" if amount == payment.amount else "refunded-partial"
    payment.refund_reason = reason
    payment.refunded_by_user_id = user_id
    payment.refunded_at = datetime.now()
    
    # Log to audit
    log_audit(
        entity_type="payment",
        entity_id=payment_id,
        action="refund",
        after_json={"amount": str(amount), "reason": reason},
        user_id=user_id
    )
    
    db.commit()
```

### Fulfillment Workflow

**Mark Order as "Working":**
When user calls `POST /api/v1/orders/{order_id}/fulfillment/start`:
1. Create/update fulfillment task
2. Set `assigned_to_user_id` to current user
3. Set `started_at` timestamp
4. Update order status to `Preparing`

**Item Status Updates:**
- Inventory staff can update item status: `pending` → `start_making` → `item_done` → `ready_for_pickup`
- When ALL items reach `ready_for_pickup` → Order status auto-updates to `Pending for Bill`

**Implementation Example:**
```python
def start_fulfillment(order_id: int, user_id: int, db: Session):
    """Mark order as working and assign to user."""
    order = db.query(Order).filter(Order.id == order_id).first()
    
    # Create or update fulfillment task
    task = db.query(FulfillmentTask).filter(
        FulfillmentTask.order_id == order_id
    ).first()
    
    if not task:
        task = FulfillmentTask(
            store_id=order.store_id,
            order_id=order_id,
            status="preparing"
        )
        db.add(task)
    
    task.assigned_to_user_id = user_id
    task.started_at = datetime.now()
    order.status = "Preparing"
    
    db.commit()
```

### Audit Logging

**Critical Operations to Log:**
- Product creation/updates/deletes
- Order status changes
- Payment recording and refunds
- User creation/updates/deletes
- Role assignments
- Discount creation/updates

**Audit Log Fields:**
- `store_id`, `actor_user_id`, `entity_type`, `entity_id`, `action`, `before_json`, `after_json`, `created_at`, `ip_address`

**Implementation Example:**
```python
def log_audit(
    store_id: int,
    entity_type: str,
    entity_id: int,
    action: str,
    before_json: dict = None,
    after_json: dict = None,
    user_id: int = None,
    ip_address: str = None,
    db: Session = None
):
    """Log audit trail entry."""
    audit = AuditLog(
        store_id=store_id,
        actor_user_id=user_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        before_json=json.dumps(before_json) if before_json else None,
        after_json=json.dumps(after_json) if after_json else None,
        ip_address=ip_address,
        created_at=datetime.now()
    )
    db.add(audit)
    db.commit()
```

### Timezone Handling

**Rules:**
- Server uses UTC for internal operations
- Each store has its own timezone (`stores.timezone`)
- Convert to store timezone when displaying times to users
- Use store timezone for store hours validation
- Order number generation uses store timezone

**Implementation:**
```python
from pytz import timezone as tz
from datetime import datetime

def to_store_timezone(dt: datetime, store_timezone: str) -> datetime:
    """Convert UTC datetime to store timezone."""
    store_tz = tz(store_timezone)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tz('UTC'))
    return dt.astimezone(store_tz)

def get_store_local_time(store_timezone: str) -> datetime:
    """Get current time in store's timezone."""
    store_tz = tz(store_timezone)
    return datetime.now(store_tz)
```

---

## Additional Configuration Details

### Logging Configuration

**Log Levels:**
- `DEBUG` - Development (detailed information)
- `INFO` - Production (general information)
- `WARNING` - Warnings (non-critical issues)
- `ERROR` - Errors (critical issues)

**Log Output:**
- Development: Console output
- Production: File logging (optional, in `logs/` directory)
- Use `RotatingFileHandler` for log rotation

**Implementation:**
```python
import logging
from logging.handlers import RotatingFileHandler

def setup_logging(log_level: str = "INFO", log_file: str = None):
    """Configure logging."""
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    if log_file:
        handler = RotatingFileHandler(log_file, maxBytes=10485760, backupCount=5)
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        logging.getLogger().addHandler(handler)
```

### Rate Limiting

**Limits:**
- Public APIs: 100 requests per minute per IP
- Authenticated APIs: 1000 requests per minute per user

**Implementation (using slowapi):**
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@router.post("/api/v1/orders")
@limiter.limit("100/minute")  # Public endpoint
async def create_order(...):
    ...
```

---

## Best Practices

### Code Style
- Follow PEP 8 Python style guide
- Use type hints for all function parameters and return values
- Keep functions small and focused (single responsibility)
- Use meaningful variable and function names
- Add docstrings to all public functions and classes

### Error Handling
- Use custom exceptions for business logic errors
- Always log errors with context
- Return user-friendly error messages
- Never expose stack traces in production

### Database
- Always use transactions for multi-step operations
- Use database indexes for frequently queried fields
- Avoid N+1 query problems (use eager loading)
- Use connection pooling

### Security
- Never commit secrets to version control
- Hash all passwords (bcrypt, 12 rounds minimum)
- Validate and sanitize all user input
- Use parameterized queries (SQLAlchemy handles this)
- Implement rate limiting on public endpoints
- Use HTTPS in production (via reverse proxy)
- Configure CORS to restrict allowed origins
- Validate file uploads (type, size, filename sanitization)
- Never expose stack traces in production error messages

### Performance
- Use database indexes appropriately
- Implement pagination for all list endpoints
- Cache frequently accessed data when appropriate
- Use async/await for I/O operations
- Profile and optimize bottlenecks

### Testing
- Write tests before or alongside code (TDD)
- Test edge cases and error conditions
- Keep tests independent and isolated
- Use fixtures for common test data
- Mock external dependencies
- **Coverage Requirements**: 100% API coverage, >95% unit test coverage
- Generate coverage reports during build
- Use separate test database for integration tests

---

## Troubleshooting

### Database Connection Issues

**Problem**: Cannot connect to database
```bash
# Check database is running
# MSSQL: Check SQL Server service
# MySQL: Check MySQL service

# Verify connection string in .env
# Test connection with database client
```

### Migration Issues

**Problem**: Migration fails
```bash
# Check migration file for syntax errors
# Verify database state matches expected state
# Rollback and reapply: alembic downgrade -1 && alembic upgrade head
```

### Import Errors

**Problem**: Module not found
```bash
# Ensure virtual environment is activated
# Reinstall dependencies: pip install -r requirements.txt
# Check PYTHONPATH includes src/backend
```

### Port Already in Use

**Problem**: Port 8000 already in use
```bash
# Change port in .env: API_PORT=8001
# Or kill process using port:
# Windows: netstat -ano | findstr :8000
# Linux/Mac: lsof -i :8000
```

### Test Failures

**Problem**: Tests fail with database errors
```bash
# Ensure test database is set up
# Check test database connection string
# Run migrations on test database
# Clear test database: pytest --setup-db
```

---

### Business Logic
- Always validate business rules server-side (never trust client)
- Use transactions for multi-step operations
- Implement proper error handling with clear messages
- Log all critical operations to audit trail
- Follow order lifecycle and status transition rules strictly
- Validate discounts at order creation time (not at cart time)
- Lock discount amounts once order is created
- Use store timezone for all time-based operations
- Auto-update order status based on item statuses

### Multi-Language
- Always provide fallback to default language (English)
- Use translation tables for all customer-facing content
- Support language parameter in all catalog endpoints
- Cache translations for performance
- Generate receipts in selected language if available

---

## Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **SQLAlchemy Documentation**: https://docs.sqlalchemy.org/
- **Alembic Documentation**: https://alembic.sqlalchemy.org/
- **Pydantic Documentation**: https://docs.pydantic.dev/
- **Pytest Documentation**: https://docs.pytest.org/
- **WeasyPrint Documentation**: https://weasyprint.org/ (for PDF generation)
- **Jinja2 Documentation**: https://jinja.palletsprojects.com/ (for templates)

---

## Getting Help

- Review requirement documents in `doc/` folder
- Check API documentation at `/docs` endpoint
- Review existing code for examples
- Consult team members or project lead

---

**Last Updated**: 2024
**Version**: 1.0

