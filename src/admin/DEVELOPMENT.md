# MiniStore Admin Portal Development Guide

## Table of Contents
1. [Overview](#overview)
2. [Project Structure](#project-structure)
3. [Prerequisites](#prerequisites)
4. [Initial Setup](#initial-setup)
5. [Development Workflow](#development-workflow)
6. [API Integration](#api-integration)
7. [Feature Implementation Guide](#feature-implementation-guide)
8. [UI/UX Requirements](#uiux-requirements)
9. [Multi-Language Support](#multi-language-support)
10. [Authentication & Authorization](#authentication--authorization)
11. [Best Practices](#best-practices)
12. [Testing](#testing)
13. [Troubleshooting](#troubleshooting)

---

## Overview

The MiniStore Admin Portal is a React-based web application that provides comprehensive management capabilities for store owners and administrators. It serves as the central control panel for configuring and managing all aspects of store operations.

### Key Responsibilities
- **Store Configuration**: Settings, hours, branding, tax, language configuration
- **Product Management**: Products, categories, modifiers, images, translations
- **Order Management**: View, monitor, and manage orders
- **User & Role Management**: Manage system users and permissions
- **Discount Management**: Create and manage discounts
- **Table Management**: Manage dining tables for dine-in ordering
- **Stock (BOH) Tracking**: View and update stock levels
- **Payment Management**: View payments, process refunds and voids
- **Reporting**: Generate order and sales reports
- **Receipt Generation**: Generate receipts for orders

### Technology Stack
- **Frontend Framework**: React
- **Backend API**: FastAPI (Python) - See `src/backend/DEVELOPMENT.backend.md`
- **API Base URL**: `http://localhost:8000/api/v1`
- **Database**: Microsoft SQL Server (MSSQL)

### Reference Documents
- **Admin Requirements**: `doc/requirement.admin.md` - Complete feature specifications
- **Backend Requirements**: `doc/requirement.backend.md` - Backend architecture and database
- **API Summary**: `doc/requirement.api.summary.md` - All API endpoints (117 total)
- **Main Requirements**: `doc/requirement.main.md` - High-level system overview
- **Backend Development Guide**: `src/backend/DEVELOPMENT.backend.md` - Backend setup and development

---

## Project Structure

```
src/admin/
├── public/                 # Static assets
├── src/
│   ├── components/        # Reusable React components
│   │   ├── common/        # Common UI components (buttons, inputs, etc.)
│   │   ├── layout/        # Layout components (header, sidebar, etc.)
│   │   ├── products/      # Product management components
│   │   ├── orders/        # Order management components
│   │   ├── users/         # User management components
│   │   └── ...
│   ├── pages/             # Page components (routes)
│   │   ├── Dashboard.jsx
│   │   ├── Products/
│   │   ├── Orders/
│   │   ├── Users/
│   │   ├── Settings/
│   │   └── ...
│   ├── services/          # API service layer
│   │   ├── api.js         # API client configuration
│   │   ├── auth.js        # Authentication API calls
│   │   ├── products.js    # Product API calls
│   │   ├── orders.js      # Order API calls
│   │   ├── stores.js      # Store API calls
│   │   └── ...
│   ├── hooks/             # Custom React hooks
│   │   ├── useAuth.js
│   │   ├── useLanguage.js
│   │   └── ...
│   ├── context/           # React context providers
│   │   ├── AuthContext.js
│   │   ├── LanguageContext.js
│   │   └── ...
│   ├── utils/             # Utility functions
│   │   ├── validation.js
│   │   ├── formatting.js
│   │   └── ...
│   ├── styles/            # Global styles
│   ├── App.jsx            # Main app component
│   └── index.js           # Entry point
├── package.json
├── .env                   # Environment variables
└── DEVELOPMENT.md         # This file
```

---

## Prerequisites

### Required Software
- **Node.js**: Version 18.x or higher (LTS version recommended)
- **Package Manager**: `npm` (comes with Node.js) or `yarn` or `pnpm`
- **Git**: For version control

### Development Tools (Recommended)
- **Code Editor**: VS Code, WebStorm, or any preferred IDE
- **Browser DevTools**: Chrome DevTools or Firefox DevTools
- **API Testing**: Postman, Insomnia, or use FastAPI's Swagger UI (`http://localhost:8000/docs`)

### Backend Requirements
- **Backend API**: Must be running (see `src/backend/DEVELOPMENT.backend.md`)
- **Database**: Microsoft SQL Server must be running and accessible
- **API Base URL**: `http://localhost:8000` (default)

---

## Initial Setup

### 1. Navigate to Admin Folder
```bash
cd src/admin
```

### 2. Install Dependencies
```bash
# Using npm
npm install

# Or using yarn
yarn install

# Or using pnpm
pnpm install
```

### 3. Configure Environment Variables

Create a `.env` file in `src/admin/`:

```env
# API Configuration
REACT_APP_API_BASE_URL=http://localhost:8000
REACT_APP_API_VERSION=v1

# Environment
REACT_APP_ENVIRONMENT=development

# Feature Flags (if needed)
REACT_APP_ENABLE_FEATURE_X=true
```

### 4. Start Development Server
```bash
# Using npm
npm start

# Or using yarn
yarn start

# Or using pnpm
pnpm start
```

The admin portal will be available at: `http://localhost:3000` (or next available port)

### 5. Verify Backend Connection

Ensure the backend API is running:
- Backend URL: `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health` (if available)

---

## Development Workflow

### 1. Create a Feature Branch
```bash
git checkout -b feature/your-feature-name
```

### 2. Implement Feature
- Follow code organization guidelines
- Create components in appropriate folders
- Add API service methods for backend calls
- Implement proper error handling
- Add loading states and user feedback

### 3. Test Feature
- Test in browser (manual testing)
- Verify API integration
- Test responsive design (desktop, tablet, mobile)
- Test multi-language support (if applicable)

### 4. Commit Changes
```bash
git add .
git commit -m "feat: add product image upload functionality"
```

### 5. Push and Create Pull Request
```bash
git push origin feature/your-feature-name
```

---

## API Integration

### API Client Setup

Create a centralized API client (`src/services/api.js`):

```javascript
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';
const API_VERSION = process.env.REACT_APP_API_VERSION || 'v1';

const apiClient = axios.create({
  baseURL: `${API_BASE_URL}/api/${API_VERSION}`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - Add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - Handle errors and token refresh
apiClient.interceptors.response.use(
  (response) => response.data, // Return data directly
  async (error) => {
    if (error.response?.status === 401) {
      // Handle token refresh or redirect to login
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default apiClient;
```

### API Response Format

All API responses follow a standardized format (see `doc/requirement.api.summary.md`):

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

### Service Layer Example

Create service files for each resource (`src/services/products.js`):

```javascript
import apiClient from './api';

export const productService = {
  // List products
  listProducts: async (params) => {
    const response = await apiClient.get('/products', { params });
    return response;
  },

  // Get product details
  getProduct: async (productId, language) => {
    const params = language ? { language } : {};
    const response = await apiClient.get(`/products/${productId}`, { params });
    return response.data;
  },

  // Create product
  createProduct: async (productData) => {
    const response = await apiClient.post('/products', productData);
    return response.data;
  },

  // Update product
  updateProduct: async (productId, productData) => {
    const response = await apiClient.put(`/products/${productId}`, productData);
    return response.data;
  },

  // Delete product
  deleteProduct: async (productId) => {
    await apiClient.delete(`/products/${productId}`);
  },

  // Upload product image
  uploadProductImage: async (productId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await apiClient.post(
      `/products/${productId}/image`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  },
};
```

---

## Feature Implementation Guide

This section provides implementation guidance for each major feature area. Refer to `doc/requirement.admin.md` for complete requirements.

### 1. Authentication & Access Control

#### Login Flow
- **Endpoint**: `POST /api/v1/auth/login`
- **Request**: `{ email, password }`
- **Response**: `{ data: { access_token, refresh_token, user } }`
- **Storage**: Store tokens in `localStorage` or `sessionStorage`
- **Redirect**: Redirect to dashboard after successful login

**Implementation:**
```javascript
// src/services/auth.js
export const authService = {
  login: async (email, password) => {
    const response = await apiClient.post('/auth/login', { email, password });
    const { access_token, refresh_token, user } = response.data;
    localStorage.setItem('access_token', access_token);
    localStorage.setItem('refresh_token', refresh_token);
    return { user, access_token, refresh_token };
  },

  logout: async () => {
    await apiClient.post('/auth/logout');
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  },

  getCurrentUser: async () => {
    const response = await apiClient.get('/auth/me');
    return response.data;
  },

  refreshToken: async () => {
    const refreshToken = localStorage.getItem('refresh_token');
    const response = await apiClient.post('/auth/refresh', {
      refresh_token: refreshToken,
    });
    const { access_token } = response.data;
    localStorage.setItem('access_token', access_token);
    return access_token;
  },
};
```

#### Role-Based Access
- **Endpoint**: `GET /api/v1/auth/roles`
- **Check Permissions**: Verify user roles before showing/hiding features
- **Protected Routes**: Use route guards to restrict access

### 2. Store Management

#### Store Settings
- **Get Store**: `GET /api/v1/stores/{store_id}`
- **Update Store**: `PUT /api/v1/stores/{store_id}`
- **Settings Include**: Name, timezone, currency, tax_rate, is_open, contact info (address, phone, email)

#### Store Hours
- **Get Hours**: `GET /api/v1/stores/{store_id}/hours`
- **Update Hours**: `PUT /api/v1/stores/{store_id}/hours`
- **Check Open Status**: `GET /api/v1/stores/{store_id}/is-open`
- **UI**: Form with day-of-week inputs for open/close times

#### Branding Management
- **Upload Icon**: `POST /api/v1/stores/{store_id}/branding/icon`
- **Upload Logo**: `POST /api/v1/stores/{store_id}/branding/logo`
- **Upload Background**: `POST /api/v1/stores/{store_id}/branding/background`
- **Delete Assets**: `DELETE /api/v1/stores/{store_id}/branding/{type}`
- **Update Theme**: `PUT /api/v1/stores/{store_id}/branding/theme`
- **File Requirements**: 
  - Icon: ICO, PNG (32x32 or 16x16)
  - Logo: PNG, JPEG, SVG (recommended)
  - Background: JPEG, PNG, WebP (1920x1080 recommended)
  - Max sizes: 5MB for branding assets

#### Language Configuration
- **Get Languages**: `GET /api/v1/stores/{store_id}/languages`
- **Update Languages**: `PUT /api/v1/stores/{store_id}/languages`
- **Supported Languages**: English (en), French (fr), Chinese (zh)
- **Default Language**: English (always required)

### 3. Product Management

#### Categories
- **List Categories**: `GET /api/v1/categories?store_id={id}&language={lang}`
- **Get Category**: `GET /api/v1/categories/{category_id}?language={lang}`
- **Create Category**: `POST /api/v1/categories`
- **Update Category**: `PUT /api/v1/categories/{category_id}`
- **Delete Category**: `DELETE /api/v1/categories/{category_id}`
- **Translations**: 
  - `GET /api/v1/categories/{category_id}/translations`
  - `POST /api/v1/categories/{category_id}/translations`
  - `DELETE /api/v1/categories/{category_id}/translations/{language_code}`

#### Products
- **List Products**: `GET /api/v1/products?store_id={id}&category_id={id}&is_active={bool}&search={term}&language={lang}&page={page}&limit={limit}`
- **Get Product**: `GET /api/v1/products/{product_id}?language={lang}`
- **Create Product**: `POST /api/v1/products`
- **Update Product**: `PUT /api/v1/products/{product_id}`
- **Delete Product**: `DELETE /api/v1/products/{product_id}`
- **Upload Image**: `POST /api/v1/products/{product_id}/image` (multipart/form-data)
- **Delete Image**: `DELETE /api/v1/products/{product_id}/image`
- **File Requirements**: JPEG, PNG, WebP, Max 2MB
- **Translations**: Same pattern as categories

#### Product Options / Modifiers
- **Get Options**: `GET /api/v1/products/{product_id}/options?language={lang}`
- **Create Option Group**: `POST /api/v1/products/{product_id}/options`
- **Update Option**: `PUT /api/v1/product-options/{option_id}`
- **Delete Option**: `DELETE /api/v1/product-options/{option_id}`
- **Add Option Value**: `POST /api/v1/product-options/{option_id}/values`
- **Update Option Value**: `PUT /api/v1/product-option-values/{value_id}`
- **Delete Option Value**: `DELETE /api/v1/product-option-values/{value_id}`
- **Translations**: Available for both option groups and values

### 4. Discount Management

- **List Discounts**: `GET /api/v1/discounts?store_id={id}&is_active={bool}`
- **Get Discount**: `GET /api/v1/discounts/{discount_id}`
- **Create Discount**: `POST /api/v1/discounts`
- **Update Discount**: `PUT /api/v1/discounts/{discount_id}`
- **Delete Discount**: `DELETE /api/v1/discounts/{discount_id}`
- **Discount Types**: Percentage or Fixed Amount
- **Date Range**: Optional start_at and end_at
- **Translations**: Available for discount names

### 5. Order Management

#### Order Viewing
- **List Orders**: `GET /api/v1/orders?store_id={id}&status={status}&date_from={date}&date_to={date}&page={page}&limit={limit}`
- **Get Order**: `GET /api/v1/orders/{order_id}`
- **Update Order**: `PUT /api/v1/orders/{order_id}` (notes, customer info)
- **Cancel Order**: `DELETE /api/v1/orders/{order_id}`

#### Order Status Management
- **Update Status**: `PUT /api/v1/orders/{order_id}/status`
- **Status History**: `GET /api/v1/orders/{order_id}/status`
- **Order Statuses**: New, Preparing, Pending for Bill, Paid, Completed, Cancelled

#### Receipt Generation
- **Get Receipt**: `GET /api/v1/orders/{order_id}/receipt?format=text|html&printer_width=58|80|112&language=en|fr|zh`
- **Formats**: Plain text (default, for receipt printers) or HTML (for web display)
- **Printer Widths**: 58mm (48 chars), 80mm (64 chars), 112mm (80 chars)
- **Multi-Language**: Receipts can be generated in selected language

### 6. User & Role Management

#### User Management
- **List Users**: `GET /api/v1/users?store_id={id}&role={role}&status={status}`
- **Get User**: `GET /api/v1/users/{user_id}`
- **Create User**: `POST /api/v1/users`
- **Update User**: `PUT /api/v1/users/{user_id}`
- **Delete User**: `DELETE /api/v1/users/{user_id}`
- **Get User Roles**: `GET /api/v1/users/{user_id}/roles`
- **Assign Roles**: `PUT /api/v1/users/{user_id}/roles`

#### Role Management
- **List Roles**: `GET /api/v1/roles`
- **Create Role**: `POST /api/v1/roles`
- **Update Role**: `PUT /api/v1/roles/{role_id}`
- **Default Roles**: Admin, Cashier, BackOfHouseStaff

### 7. Table Management

- **List Tables**: `GET /api/v1/stores/{store_id}/tables`
- **Get Table**: `GET /api/v1/tables/{table_id}`
- **Create Table**: `POST /api/v1/stores/{store_id}/tables`
- **Update Table**: `PUT /api/v1/tables/{table_id}`
- **Delete Table**: `DELETE /api/v1/tables/{table_id}`
- **Note**: Tables must be created before customers can use them for ordering

### 8. BackOfHouse (Stock) Management

- **List items**: `GET /api/v1/backofhouse/items?store_id={id}&product_id={id}`
- **Get item**: `GET /api/v1/backofhouse/items/{item_id}`
- **Update item**: `PUT /api/v1/backofhouse/items/{item_id}`
- **Record adjustment**: `POST /api/v1/backofhouse/items/{item_id}/adjust`
- **List movements**: `GET /api/v1/backofhouse/movements?product_id={id}&date_from={date}&date_to={date}`
- **Get product stock**: `GET /api/v1/backofhouse/products/{product_id}/stock`

### 9. Payment Management

- **Get Payments**: `GET /api/v1/orders/{order_id}/payments`
- **Get Payment**: `GET /api/v1/payments/{payment_id}`
- **Update Payment**: `PUT /api/v1/payments/{payment_id}`
- **Process Refund**: `POST /api/v1/payments/{payment_id}/refund` (requires reason)
- **Void Payment**: `POST /api/v1/payments/{payment_id}/void` (requires reason)
- **Permissions**: Only Admin and Cashier can process refunds/voids

### 10. Reporting

- **Order Summary**: `GET /api/v1/reports/orders/summary?date_from={date}&date_to={date}&status={status}`
- **Daily Order Report**: `GET /api/v1/reports/orders/daily?date={date}`
- **Sales Report**: `GET /api/v1/reports/sales?date_from={date}&date_to={date}`
- **Export Report**: `POST /api/v1/reports/export` (format TBD: CSV, PDF, etc.)

### 11. UI Label Management (Multi-Language)

- **Get All Labels**: `GET /api/v1/stores/{store_id}/ui-labels?language={lang}`
- **Get Specific Label**: `GET /api/v1/stores/{store_id}/ui-labels/{label_key}?language={lang}`
- **Create/Update Label**: `POST /api/v1/stores/{store_id}/ui-labels`
- **Delete Label**: `DELETE /api/v1/stores/{store_id}/ui-labels/{label_key}/{language_code}`
- **Label Keys**: Use dot notation (e.g., `button.add_to_cart`, `label.total`, `message.order_placed`)

---

## UI/UX Requirements

### Responsive Design

All pages must support responsive design across device types:

- **Desktop** (1920px, 1366px, 1280px and above):
  - Full-featured experience
  - Side navigation
  - Multi-column layouts
  - Data tables with all columns visible

- **Tablet** (768px - 1024px):
  - Optimized layout
  - Collapsible navigation
  - Adjusted column widths
  - Responsive tables (horizontal scroll if needed)

- **Mobile** (320px - 767px):
  - Mobile-friendly interface
  - Hamburger menu
  - Single-column layouts
  - Touch-optimized controls
  - Responsive tables (horizontal scroll or card view)

### Key Workflows

1. **Product Management**:
   - Easy product creation with image upload
   - Drag-and-drop or file picker for images
   - Quick category assignment
   - Translation management interface

2. **Order Management**:
   - Quick order lookup (search by order number, customer, date)
   - Status update with confirmation
   - Receipt generation with format selection

3. **User Management**:
   - Simple user creation form
   - Role assignment with checkboxes
   - User status toggle (active/disabled)

4. **Store Settings**:
   - Clear configuration interface
   - Store hours configuration (day-by-day form)
   - Branding upload with preview
   - Theme color picker

### Data Tables

- **Sortable**: Click column headers to sort
- **Filterable**: Filter by status, date range, etc.
- **Pagination**: Show pagination controls
- **Responsive**: Horizontal scroll on mobile if needed
- **Actions**: Action buttons (edit, delete) in each row

### Search Functionality

- **Quick Search**: Search bar in header for global search
- **Contextual Search**: Search within specific pages (products, orders, users)
- **Search Filters**: Combine search with filters (category, status, date range)

### Error Handling

- **Clear Error Messages**: Display user-friendly error messages
- **Validation Feedback**: Show field-level validation errors
- **Confirmation Dialogs**: Confirm destructive actions (delete product, cancel order)
- **Success Feedback**: Show success messages/toasts after operations

---

## Multi-Language Support

### Language Configuration

- **Supported Languages**: English (en), French (fr), Chinese (zh)
- **Default Language**: English (always required)
- **Language Switching**: Language selector in header/navigation
- **Language Persistence**: Store selected language in localStorage

### Implementation

1. **Language Context** (`src/context/LanguageContext.js`):
```javascript
import { createContext, useContext, useState, useEffect } from 'react';

const LanguageContext = createContext();

export const LanguageProvider = ({ children }) => {
  const [language, setLanguage] = useState(
    localStorage.getItem('language') || 'en'
  );

  useEffect(() => {
    localStorage.setItem('language', language);
  }, [language]);

  return (
    <LanguageContext.Provider value={{ language, setLanguage }}>
      {children}
    </LanguageContext.Provider>
  );
};

export const useLanguage = () => useContext(LanguageContext);
```

2. **UI Labels Service** (`src/services/uiLabels.js`):
```javascript
import apiClient from './api';

let labelsCache = {};

export const uiLabelsService = {
  loadLabels: async (storeId, language) => {
    if (labelsCache[`${storeId}-${language}`]) {
      return labelsCache[`${storeId}-${language}`];
    }

    const response = await apiClient.get(
      `/stores/${storeId}/ui-labels`,
      { params: { language } }
    );
    labelsCache[`${storeId}-${language}`] = response.data;
    return response.data;
  },

  getLabel: (key, labels, fallback) => {
    return labels[key] || fallback || key;
  },
};
```

3. **Usage in Components**:
```javascript
import { useLanguage } from '../context/LanguageContext';
import { uiLabelsService } from '../services/uiLabels';

function MyComponent() {
  const { language } = useLanguage();
  const [labels, setLabels] = useState({});

  useEffect(() => {
    const loadLabels = async () => {
      const storeId = 1; // Get from context or props
      const loadedLabels = await uiLabelsService.loadLabels(storeId, language);
      setLabels(loadedLabels);
    };
    loadLabels();
  }, [language]);

  return (
    <button>
      {uiLabelsService.getLabel('button.save', labels, 'Save')}
    </button>
  );
}
```

### API Calls with Language

Always include `language` parameter in API calls:
```javascript
// Get products in selected language
const products = await productService.listProducts({
  store_id: storeId,
  language: currentLanguage,
});
```

---

## Authentication & Authorization

### Authentication Flow

1. **Login Page**: User enters email and password
2. **API Call**: `POST /api/v1/auth/login`
3. **Store Tokens**: Save `access_token` and `refresh_token` in localStorage
4. **Redirect**: Redirect to dashboard
5. **Token Refresh**: Automatically refresh token before expiration

### Protected Routes

Use route guards to protect admin-only pages:

```javascript
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

function ProtectedRoute({ children }) {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" />;
  }

  return children;
}
```

### Role-Based Access

Check user roles before showing/hiding features:

```javascript
import { useAuth } from '../context/AuthContext';

function AdminOnlyButton() {
  const { user } = useAuth();
  const isAdmin = user?.roles?.some(role => role.name === 'Admin');

  if (!isAdmin) {
    return null;
  }

  return <button>Admin Action</button>;
}
```

---

## Best Practices

### Code Organization

- **Component Structure**: Keep components small and focused
- **Service Layer**: All API calls through service layer
- **Custom Hooks**: Extract reusable logic into custom hooks
- **Context Providers**: Use context for global state (auth, language)
- **Error Boundaries**: Implement error boundaries for error handling

### State Management

- **Local State**: Use `useState` for component-specific state
- **Context**: Use context for global state (auth, language, theme)
- **Form State**: Use form libraries (react-hook-form, formik) for complex forms
- **Server State**: Consider using React Query or SWR for API data caching

### Performance

- **Code Splitting**: Use React.lazy() for route-based code splitting
- **Memoization**: Use `useMemo` and `useCallback` for expensive operations
- **Image Optimization**: Optimize images before upload, use lazy loading
- **Pagination**: Always use pagination for large lists
- **Debouncing**: Debounce search inputs and filters

### Security

- **Token Storage**: Store tokens securely (consider httpOnly cookies in production)
- **Input Validation**: Validate all user input (client-side and server-side)
- **XSS Protection**: Sanitize user input before display
- **CSRF Protection**: Include CSRF tokens in requests (if backend requires)
- **HTTPS**: Always use HTTPS in production

### Accessibility

- **Semantic HTML**: Use semantic HTML elements
- **ARIA Labels**: Add ARIA labels for screen readers
- **Keyboard Navigation**: Ensure all features are keyboard accessible
- **Color Contrast**: Maintain sufficient color contrast
- **Focus Indicators**: Provide clear focus indicators

### Error Handling

- **Try-Catch**: Wrap API calls in try-catch blocks
- **Error Messages**: Display user-friendly error messages
- **Error Logging**: Log errors to error tracking service (Sentry, etc.)
- **Fallback UI**: Provide fallback UI for error states
- **Retry Logic**: Implement retry logic for failed requests

---

## Testing

### Unit Testing

- **Framework**: Jest + React Testing Library
- **Test Files**: `*.test.js` or `*.spec.js` alongside components
- **Coverage**: Aim for >80% code coverage

### Integration Testing

- **API Integration**: Test API service methods with mock data
- **Component Integration**: Test component interactions
- **E2E Testing**: Consider Cypress or Playwright for E2E tests

### Manual Testing Checklist

- [ ] Test all CRUD operations (Create, Read, Update, Delete)
- [ ] Test form validation
- [ ] Test error handling
- [ ] Test responsive design (desktop, tablet, mobile)
- [ ] Test multi-language support
- [ ] Test authentication and authorization
- [ ] Test file uploads
- [ ] Test pagination and filtering
- [ ] Test search functionality

---

## Troubleshooting

### Common Issues

#### 1. API Connection Errors

**Problem**: Cannot connect to backend API

**Solutions**:
- Verify backend is running (`http://localhost:8000`)
- Check `REACT_APP_API_BASE_URL` in `.env`
- Check CORS configuration in backend
- Check browser console for CORS errors

#### 2. Authentication Issues

**Problem**: Token expired or invalid

**Solutions**:
- Check token expiration time
- Implement token refresh logic
- Clear localStorage and re-login
- Check token format in Authorization header

#### 3. File Upload Issues

**Problem**: File upload fails

**Solutions**:
- Check file size limits (2MB for products, 5MB for branding)
- Verify file type is allowed (JPEG, PNG, WebP)
- Check multipart/form-data header
- Check backend file upload endpoint

#### 4. Multi-Language Issues

**Problem**: Translations not loading

**Solutions**:
- Check language parameter in API calls
- Verify UI labels are created in backend
- Check language code format (en, fr, zh)
- Verify fallback to default language works

#### 5. Responsive Design Issues

**Problem**: Layout breaks on mobile/tablet

**Solutions**:
- Use CSS media queries
- Test on actual devices or browser dev tools
- Use responsive CSS frameworks (Bootstrap, Tailwind)
- Check viewport meta tag in HTML

---

## Additional Resources

### Documentation
- **React Documentation**: https://react.dev/
- **React Router**: https://reactrouter.com/
- **Axios**: https://axios-http.com/
- **FastAPI Documentation**: https://fastapi.tiangolo.com/

### Project Documents
- **Admin Requirements**: `doc/requirement.admin.md`
- **API Summary**: `doc/requirement.api.summary.md`
- **Backend Development Guide**: `src/backend/DEVELOPMENT.backend.md`

### API Documentation
- **Swagger UI**: `http://localhost:8000/docs` (when backend is running)
- **ReDoc**: `http://localhost:8000/redoc` (alternative API docs)

---

## Getting Help

- Review requirement documents in `doc/` folder
- Check API documentation at `/docs` endpoint
- Review existing code for examples
- Consult team members or project lead
- Check backend development guide for API details

---

**Last Updated**: 2024
**Version**: 1.0
