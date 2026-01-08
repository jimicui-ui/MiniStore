# MiniStore Backend Test Suite

This directory contains all tests for the MiniStore Backend API.

## Test Structure

```
tests/
├── TEST_PLAN.md              # Comprehensive test plan document
├── conftest.py               # Shared pytest fixtures and configuration
├── fixtures/                 # Test data factories and fixtures
├── unit/                     # Unit tests (services, utils, models)
├── integration/              # Integration tests (database, workflows)
├── api/                      # API endpoint tests (100% coverage required)
├── helpers/                  # Test helper utilities
└── pytest.ini               # Pytest configuration
```

## Quick Start

### 1. Install Test Dependencies

```bash
cd src/backend
pip install -r tests/requirements-test.txt
```

### 2. Set Up Test Database

The tests use MSSQL with the following connection details:
- **Server**: `localhost:1433`
- **User**: `sa`
- **Password**: `Admin123`
- **Database**: `MiniStore_Test` (default) or `MiniStore` (if using shared database)

The test database connection is configured in `conftest.py`. You can override it by setting the `TEST_DATABASE_URL` environment variable:

```bash
# Windows PowerShell
$env:TEST_DATABASE_URL="mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore_Test?driver=ODBC+Driver+17+for+SQL+Server"

# Linux/Mac
export TEST_DATABASE_URL="mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore_Test?driver=ODBC+Driver+17+for+SQL+Server"
```

**Note**: Ensure MSSQL Server is running and the test database exists before running tests.

### 3. Run Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=api --cov=domain --cov=utils --cov-report=html

# Run specific test file
pytest tests/api/test_orders.py

# Run specific test
pytest tests/api/test_orders.py::test_create_order_success

# Run only unit tests
pytest tests/unit/ -m unit

# Run only API tests
pytest tests/api/ -m api

# Run only integration tests
pytest tests/integration/ -m integration
```

## Test Coverage Requirements

- **API Endpoints**: 100% coverage (all 117 endpoints)
- **Unit Tests**: >95% code coverage
- **Critical Paths**: 100% coverage

## Test Categories

### Unit Tests (`tests/unit/`)
- Service layer business logic
- Utility functions (security, validation, file handling)
- Domain models

### Integration Tests (`tests/integration/`)
- Database operations
- Service + database interactions
- Multi-step workflows

### API Tests (`tests/api/`)
- All API endpoints
- Request/response validation
- Authentication/authorization
- Error handling

## Test Fixtures

Common fixtures are defined in `conftest.py`:
- `db_session`: Database session for each test
- `test_client`: FastAPI test client
- `async_client`: Async HTTP client
- `test_upload_dir`: Temporary upload directory

Data fixtures are in `fixtures/`:
- `test_store`: Test store instance
- `test_user`: Test user instance
- `test_product`: Test product instance
- `admin_token`: Admin authentication token
- `cashier_token`: Cashier authentication token

## Writing Tests

### Example: API Test

```python
import pytest
from httpx import AsyncClient

@pytest.mark.api
async def test_create_order_success(
    async_client: AsyncClient,
    admin_headers: dict,
    test_store,
    test_product
):
    """Test creating an order with valid data."""
    response = await async_client.post(
        "/api/v1/orders",
        headers=admin_headers,
        json={
            "store_id": test_store.id,
            "order_type": "walk-in",
            "items": [
                {
                    "product_id": test_product.id,
                    "quantity": 2,
                    "unit_price": 10.00
                }
            ]
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert "data" in data
    assert data["data"]["order_number"].startswith("ORD-")
```

### Example: Unit Test

```python
import pytest
from domain.services.order_service import OrderService

@pytest.mark.unit
def test_calculate_subtotal():
    """Test subtotal calculation."""
    items = [
        {"quantity": 2, "unit_price": 10.00},
        {"quantity": 1, "unit_price": 5.00}
    ]
    
    subtotal = OrderService.calculate_subtotal(items)
    assert subtotal == 25.00
```

## Test Data Management

- Each test uses a fresh database session
- Tests are isolated (no shared state)
- Test data is created using factories in `fixtures/factories.py`
- Database transactions are rolled back after each test

## Coverage Reports

Coverage reports are generated in:
- **HTML**: `tests/coverage_html/index.html` (detailed line-by-line)
- **XML**: `tests/coverage.xml` (for CI/CD integration)
- **Terminal**: Displayed during test execution

View HTML report:
```bash
# After running tests with coverage
open tests/coverage_html/index.html  # macOS
start tests/coverage_html/index.html  # Windows
```

## CI/CD Integration

Tests run automatically in CI/CD:
- All tests must pass
- Coverage must meet thresholds (100% API, >95% unit)
- Build fails if requirements not met

## Troubleshooting

### Database Connection Issues
- Ensure MSSQL Server is running on `localhost:1433`
- Verify test database exists (`MiniStore_Test` or as specified in `TEST_DATABASE_URL`)
- Check `TEST_DATABASE_URL` environment variable if using custom connection
- Verify ODBC Driver 17 for SQL Server is installed
- Test connection manually: `mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore_Test?driver=ODBC+Driver+17+for+SQL+Server`

### Test Failures
- Check test database state (may need reset)
- Verify test data fixtures are correct
- Check for transaction rollback issues

### Coverage Issues
- Ensure all endpoints have tests
- Check coverage report for uncovered lines
- Verify test markers are correct

## More Information

See `TEST_PLAN.md` for comprehensive test plan and detailed test scenarios.
