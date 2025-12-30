# MiniStore Backend

FastAPI-based backend API for MiniStore POS system.

## Features

- **RESTful API** with FastAPI
- **Database Support**: MSSQL and MySQL
- **Authentication**: JWT-based authentication with role-based access control
- **Order Management**: Complete order lifecycle with status tracking
- **Product Catalog**: Products, categories, options/modifiers
- **Payment Processing**: Multiple payment methods with refund/void support
- **Fulfillment**: Order preparation and fulfillment workflow
- **Inventory Management**: Stock tracking and adjustments
- **Multi-language Support**: UI labels and product translations
- **Receipt Generation**: HTML and PDF receipts (standard and thermal)
- **File Uploads**: Product images and branding assets

## Project Structure

```
src/backend/
├── api/                    # API layer
│   ├── routes/            # API route handlers
│   ├── schemas/           # Pydantic request/response models
│   ├── dependencies.py    # FastAPI dependencies
│   ├── middleware.py      # CORS, error handling, rate limiting
│   └── main.py            # FastAPI application entry point
├── domain/                # Domain layer
│   ├── models/           # SQLAlchemy ORM models (27 tables)
│   ├── services/         # Business logic services
│   └── exceptions.py     # Custom domain exceptions
├── db/                    # Database layer
│   ├── session.py        # Database session management
│   ├── base.py           # SQLAlchemy declarative base
│   ├── migrations/       # Alembic migrations
│   └── scripts/          # Database scripts (seed data)
├── utils/                # Utility modules
│   ├── security.py       # Password hashing, JWT tokens
│   ├── file_upload.py    # File upload handling
│   └── receipt_generator.py  # Receipt generation
├── tests/                # Test suite
│   ├── unit/             # Unit tests
│   ├── api/              # API endpoint tests
│   └── integration/      # Integration tests
├── config.py             # Configuration management
├── requirements.txt      # Python dependencies
└── alembic.ini           # Alembic configuration

```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update with your database credentials:

```bash
DATABASE_URL=mssql+pyodbc://username:password@localhost:1433/ministore?driver=ODBC+Driver+17+for+SQL+Server
JWT_SECRET_KEY=your-secret-key-here
```

### 3. Create Database

Run the database scripts in `database/mssql/` or `database/mysql/`:

```bash
# MSSQL
sqlcmd -S localhost -d ministore -i database/mssql/01_create_tables.sql
sqlcmd -S localhost -d ministore -i database/mssql/02_seed_data.sql
```

### 4. Run Migrations (Optional)

```bash
alembic upgrade head
```

### 5. Run Server

```bash
python -m api.main
# Or
uvicorn api.main:app --reload
```

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/unit/test_auth_service.py
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/refresh` - Refresh token
- `GET /api/v1/auth/me` - Get current user

### Orders
- `POST /api/v1/orders` - Create order
- `GET /api/v1/orders` - List orders
- `GET /api/v1/orders/{id}` - Get order details
- `PUT /api/v1/orders/{id}/status` - Update order status

### Products
- `GET /api/v1/products` - List products
- `POST /api/v1/products` - Create product
- `GET /api/v1/products/{id}` - Get product details

### Payments
- `POST /api/v1/payments` - Create payment
- `GET /api/v1/orders/{id}/payments` - Get order payments

See full API documentation at `/docs` endpoint.

## Business Rules

### Order Lifecycle
1. **New** → Order created
2. **Preparing** → Order being prepared
3. **Pending for Bill** → All items ready, waiting for payment
4. **Paid** → Payment processed
5. **Completed** → Order completed
6. **Cancelled** → Order cancelled

### Tax Calculation
- Tax is calculated on `(subtotal - discount_amount) * tax_rate`
- Applied after discounts

### Discount Validation
- Discounts are validated at order creation time
- Once applied, discount amounts are locked
- Discounts must be active and within date range

## Development

### Code Style
- Follow PEP 8
- Use type hints
- Document all public functions

### Testing Requirements
- Unit tests: >95% coverage
- API tests: 100% endpoint coverage
- Integration tests: Critical workflows

## License

Proprietary - MiniStore

