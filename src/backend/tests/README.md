# MiniStore Backend Tests

This directory contains all tests for the MiniStore backend API.

## Test Structure

```
tests/
├── unit/          # Unit tests for domain services
├── api/           # API endpoint tests
└── integration/   # Integration tests
```

## Running Tests

### Run all tests
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=. --cov-report=html
```

### Run specific test file
```bash
pytest tests/unit/test_auth_service.py
```

### Run specific test
```bash
pytest tests/unit/test_auth_service.py::test_login_success
```

### Run by marker
```bash
pytest -m unit          # Run only unit tests
pytest -m api           # Run only API tests
pytest -m integration   # Run only integration tests
```

## Test Coverage

Target: >95% coverage for all services

Current coverage can be viewed by running:
```bash
pytest --cov=. --cov-report=html
```

Then open `htmlcov/index.html` in a browser.

## Test Database

All tests use MSSQL database configured via `DATABASE_URL` environment variable in `.env` file.

**Required Setup:**
1. Ensure you have a `.env` file in the `src/backend/` directory
2. Set `DATABASE_URL` to your MSSQL connection string:
   ```
   DATABASE_URL=mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?driver=ODBC+Driver+17+for+SQL+Server
   ```
3. Ensure the database exists and tables are created (run migration scripts if needed)

**Note:** Tests use transactions with rollback to clean up test data after each test, so your database data should remain intact.

## Writing Tests

### Unit Tests
- Test individual service methods
- Mock database dependencies
- Test business logic in isolation

### API Tests
- Test HTTP endpoints
- Test authentication/authorization
- Test request/response validation

### Integration Tests
- Test full workflows
- Use real database connections
- Test cross-service interactions

