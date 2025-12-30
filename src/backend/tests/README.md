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

Tests use an in-memory SQLite database by default (configured in `conftest.py`).

For integration tests that require a real database, set the `TEST_DATABASE_URL` environment variable.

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

