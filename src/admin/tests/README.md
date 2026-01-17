# Admin Portal Test Suite

This directory contains comprehensive tests for the MiniStore Admin Portal.

## Test Structure

```
tests/
├── setup.js                 # Test configuration and global mocks
├── utils/                   # Utility function tests
│   ├── formatting.test.js
│   ├── validation.test.js
│   └── constants.test.js
├── services/                # Service/API tests
│   ├── auth.test.js
│   ├── products.test.js
│   ├── categories.test.js
│   ├── orders.test.js
│   ├── dashboard.test.js
│   ├── stores.test.js
│   └── users.test.js
├── hooks/                   # Custom hook tests
│   ├── useDebounce.test.js
│   └── useLocalStorage.test.js
├── components/              # Component tests
│   ├── Button.test.jsx
│   └── Input.test.jsx
└── contexts/                # Context provider tests
    ├── AuthContext.test.jsx
    └── ToastContext.test.jsx
```

## Running Tests

```bash
# Run all tests
npm test

# Run tests in watch mode
npm test -- --watch

# Run tests with UI
npm run test:ui

# Run tests with coverage
npm run test:coverage
```

## Test Coverage

- **Utils**: Formatting, validation, and constants
- **Services**: All API service functions
- **Hooks**: Custom React hooks
- **Components**: Common UI components
- **Contexts**: Context providers

## Writing New Tests

When adding new features, ensure you:

1. Create corresponding test files in the appropriate directory
2. Follow the existing test patterns
3. Mock external dependencies (API calls, localStorage, etc.)
4. Test both success and error cases
5. Maintain test coverage above 80%

## Test Utilities

- **Vitest**: Test runner
- **React Testing Library**: Component testing
- **@testing-library/user-event**: User interaction simulation
- **@testing-library/jest-dom**: DOM matchers
