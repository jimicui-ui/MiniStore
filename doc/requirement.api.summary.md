## MiniStore — API Summary (Backend Endpoints)

### Purpose
This document summarizes all API endpoints required for MiniStore Standard (Phase 1) based on current requirements. APIs are organized by functional area. Each endpoint should be RESTful and versioned (e.g., `/api/v1/...`).

---

## 1. Authentication & Authorization APIs

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| POST | `/api/v1/auth/login` | User login (email/username + password) | Public |
| POST | `/api/v1/auth/logout` | User logout (invalidate session/token) | Authenticated |
| POST | `/api/v1/auth/refresh` | Refresh access token using refresh token | Authenticated |
| GET | `/api/v1/auth/me` | Get current authenticated user info | Authenticated |
| GET | `/api/v1/auth/roles` | Get current user's roles and permissions | Authenticated |

**Total: 5 APIs**

---

## 2. Store Management APIs (Admin)

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/stores/{store_id}` | Get store details (name, timezone, currency, tax_rate, is_open, contact info, branding) | Admin |
| PUT | `/api/v1/stores/{store_id}` | Update store settings (name, timezone, currency, tax_rate, is_open, address, phone, email) | Admin |
| GET | `/api/v1/stores/{store_id}/settings` | Get store settings (branding, tax, etc.) | Admin |
| GET | `/api/v1/stores/{store_id}/hours` | Get store operating hours | Admin/Public |
| PUT | `/api/v1/stores/{store_id}/hours` | Update store operating hours (set hours for each day of week) | Admin |
| GET | `/api/v1/stores/{store_id}/is-open` | Check if store is currently open (based on hours and is_open flag) | Public |
| POST | `/api/v1/stores/{store_id}/branding/icon` | Upload store icon/favicon | Admin |
| POST | `/api/v1/stores/{store_id}/branding/logo` | Upload store logo | Admin |
| POST | `/api/v1/stores/{store_id}/branding/background` | Upload background picture | Admin |
| DELETE | `/api/v1/stores/{store_id}/branding/icon` | Delete store icon | Admin |
| DELETE | `/api/v1/stores/{store_id}/branding/logo` | Delete store logo | Admin |
| DELETE | `/api/v1/stores/{store_id}/branding/background` | Delete background picture | Admin |
| PUT | `/api/v1/stores/{store_id}/branding/theme` | Update theme settings (colors, fonts) | Admin |
| GET | `/api/v1/stores/{store_id}/ui-labels` | Get all UI labels for store (with language parameter) | Public/Admin |
| GET | `/api/v1/stores/{store_id}/ui-labels/{label_key}` | Get specific UI label (with language parameter) | Public/Admin |
| POST | `/api/v1/stores/{store_id}/ui-labels` | Create/update UI label translation | Admin |
| DELETE | `/api/v1/stores/{store_id}/ui-labels/{label_key}/{language_code}` | Delete UI label translation | Admin |

**Total: 17 APIs**

---

## 3. User & Role Management APIs (Admin)

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/users` | List all users (with filters: store, role, status) | Admin |
| GET | `/api/v1/users/{user_id}` | Get user details | Admin |
| POST | `/api/v1/users` | Create new user | Admin |
| PUT | `/api/v1/users/{user_id}` | Update user (name, email, status) | Admin |
| DELETE | `/api/v1/users/{user_id}` | Delete/disable user | Admin |
| GET | `/api/v1/users/{user_id}/roles` | Get user's assigned roles | Admin |
| PUT | `/api/v1/users/{user_id}/roles` | Assign/update user roles | Admin |
| GET | `/api/v1/roles` | List all roles | Admin |
| POST | `/api/v1/roles` | Create new role | Admin |
| PUT | `/api/v1/roles/{role_id}` | Update role | Admin |

**Total: 10 APIs**

---

## 4. Catalog Management APIs

### 4.1 Categories

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/categories` | List categories (with filters: store, active, language=en|fr|zh) | Public (for customer) / Admin |
| GET | `/api/v1/categories/{category_id}` | Get category details (with language parameter) | Public (for customer) / Admin |
| POST | `/api/v1/categories` | Create category | Admin |
| PUT | `/api/v1/categories/{category_id}` | Update category | Admin |
| DELETE | `/api/v1/categories/{category_id}` | Delete/disable category | Admin |

**Total: 5 APIs**

### 4.2 Products

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/products` | List products (with filters: store, category, active, search, language=en|fr|zh) | Public (for customer) / Admin |
| GET | `/api/v1/products/{product_id}` | Get product details (with options/modifiers, image, language parameter) | Public (for customer) / Admin |
| POST | `/api/v1/products` | Create product | Admin |
| PUT | `/api/v1/products/{product_id}` | Update product | Admin |
| DELETE | `/api/v1/products/{product_id}` | Delete/disable product | Admin |
| POST | `/api/v1/products/{product_id}/image` | Upload product image | Admin |
| DELETE | `/api/v1/products/{product_id}/image` | Delete product image | Admin |
| GET | `/api/v1/files/{type}/{filename}` | Serve uploaded files (products, branding assets). Types: `products`, `branding/icon`, `branding/logo`, `branding/background` | Public |

**Total: 8 APIs**

### 4.3 Product Options / Modifiers

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/products/{product_id}/options` | Get product options/modifiers (with language parameter) | Public (for customer) / Admin |
| POST | `/api/v1/products/{product_id}/options` | Create product option group | Admin |
| PUT | `/api/v1/product-options/{option_id}` | Update product option group | Admin |
| DELETE | `/api/v1/product-options/{option_id}` | Delete product option group | Admin |
| POST | `/api/v1/product-options/{option_id}/values` | Add option value (e.g., "Large", "Oat Milk") | Admin |
| PUT | `/api/v1/product-option-values/{value_id}` | Update option value | Admin |
| DELETE | `/api/v1/product-option-values/{value_id}` | Delete option value | Admin |

**Total: 7 APIs**

### 4.4 Multi-Language / Translation Management (Admin)

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/stores/{store_id}/languages` | Get supported languages and default language | Admin/Public |
| PUT | `/api/v1/stores/{store_id}/languages` | Update supported languages configuration | Admin |
| GET | `/api/v1/products/{product_id}/translations` | Get all translations for product | Admin |
| POST | `/api/v1/products/{product_id}/translations` | Create/update product translation (language, name, description) | Admin |
| DELETE | `/api/v1/products/{product_id}/translations/{language_code}` | Delete product translation | Admin |
| GET | `/api/v1/categories/{category_id}/translations` | Get all translations for category | Admin |
| POST | `/api/v1/categories/{category_id}/translations` | Create/update category translation (language, name) | Admin |
| DELETE | `/api/v1/categories/{category_id}/translations/{language_code}` | Delete category translation | Admin |
| GET | `/api/v1/product-options/{option_id}/translations` | Get all translations for product option | Admin |
| POST | `/api/v1/product-options/{option_id}/translations` | Create/update product option translation | Admin |
| GET | `/api/v1/product-option-values/{value_id}/translations` | Get all translations for option value | Admin |
| POST | `/api/v1/product-option-values/{value_id}/translations` | Create/update option value translation | Admin |
| GET | `/api/v1/discounts/{discount_id}/translations` | Get all translations for discount | Admin |
| POST | `/api/v1/discounts/{discount_id}/translations` | Create/update discount translation | Admin |
| GET | `/api/v1/stores/{store_id}/ui-labels` | Get all UI labels for store (with language parameter) | Public/Admin |
| GET | `/api/v1/stores/{store_id}/ui-labels/{label_key}` | Get specific UI label (with language parameter) | Public/Admin |
| POST | `/api/v1/stores/{store_id}/ui-labels` | Create/update UI label translation | Admin |
| DELETE | `/api/v1/stores/{store_id}/ui-labels/{label_key}/{language_code}` | Delete UI label translation | Admin |

**Total: 19 APIs**

**Catalog Subtotal: 38 APIs**

---

## 5. Discount Management APIs (Admin)

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/discounts` | List discounts (with filters: store, active, date range) | Admin |
| GET | `/api/v1/discounts/{discount_id}` | Get discount details | Admin |
| POST | `/api/v1/discounts` | Create discount | Admin |
| PUT | `/api/v1/discounts/{discount_id}` | Update discount | Admin |
| DELETE | `/api/v1/discounts/{discount_id}` | Delete/disable discount | Admin |
| POST | `/api/v1/discounts/{discount_id}/apply` | Apply discount to order (if applicable). **Note**: Discount validity is checked at order creation time. If discount expires or becomes inactive, it will be rejected. See order creation API for discount validation details. | Customer/Cashier |

**Total: 6 APIs**

---

## 6. Table / QR Code Management APIs

### 6.1 Dining Tables (Admin)

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/stores/{store_id}/tables` | List dining tables | Admin |
| GET | `/api/v1/tables/{table_id}` | Get table details | Admin |
| POST | `/api/v1/stores/{store_id}/tables` | Create dining table | Admin |
| PUT | `/api/v1/tables/{table_id}` | Update table (name, area, capacity, active) | Admin |
| DELETE | `/api/v1/tables/{table_id}` | Delete/disable table | Admin |

**Total: 5 APIs**

### 6.2 QR Code Resolution (Customer Portal)

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/qr/{code}` | Resolve QR code → store/table context | Public |
| POST | `/api/v1/qr/validate-table` | Validate table number → store/table context | Public |
| POST | `/api/v1/qr/validate-email` | Validate email for takeout ordering context | Public |
| POST | `/api/v1/qr/walk-in` | Start walk-in/counter ordering context (no table, no email; store-only) | Public |

**Total: 4 APIs**

**Table/QR Subtotal: 9 APIs**

---

## 7. Order Management APIs

### 7.1 Order CRUD

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| POST | `/api/v1/orders` | Create new order (with all items, discounts, tax calculation in single request). Customer portal submits entire cart as order. Supports: dine-in (with table_id), takeaway (with customer_email), walk-in/counter (no table_id, no customer_email). Optional: `ignore_store_hours` (boolean) parameter for Admin/Cashier to override store hours validation. **Discount validation**: Discounts are validated at order creation time - if a discount expires or becomes inactive between cart creation and order submission, the discount will be rejected and order creation will fail with an error. Once an order is created, discount amounts are locked and will not change even if the discount expires later. | Customer/Cashier |
| GET | `/api/v1/orders/{order_id}` | Get order details (with items, options, status, item statuses) | Customer/Cashier/Admin/BackOfHouse |
| GET | `/api/v1/orders` | List orders (with filters: store, status, date range, customer). Status values: New, Preparing, Pending for Bill, Paid, Completed, Cancelled | Admin/Cashier/BackOfHouse |
| PUT | `/api/v1/orders/{order_id}` | Update order (notes, customer info) | Admin/Cashier |
| DELETE | `/api/v1/orders/{order_id}` | Cancel order | Admin/Cashier |

**Total: 5 APIs**

### 7.2 Order Items

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| POST | `/api/v1/orders/{order_id}/items` | Add item to order (with options/modifiers). Allowed when order status is New, Preparing, or Pending for Bill | Customer/Cashier |
| PUT | `/api/v1/order-items/{item_id}` | Update order item (quantity, options, notes). Allowed when order status is New, Preparing, or Pending for Bill | Customer/Cashier |
| DELETE | `/api/v1/order-items/{item_id}` | Remove item from order. Allowed when order status is New, Preparing, or Pending for Bill | Customer/Cashier |
| GET | `/api/v1/orders/{order_id}/items` | Get all items in order with their statuses (pending, start_making, item_done, ready_for_pickup) | Customer/Cashier/Admin/BackOfHouse |

**Total: 4 APIs**

### 7.3 Order Status / Lifecycle

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| PUT | `/api/v1/orders/{order_id}/status` | Update order status (New → Preparing → Pending for Bill → Paid → Completed/Cancelled) | Admin/BackOfHouse |
| PUT | `/api/v1/order-items/{item_id}/status` | Update item status (pending → start_making → item_done → ready_for_pickup) | BackOfHouse |
| GET | `/api/v1/orders/{order_id}/status` | Get order status history | Admin/BackOfHouse |

**Total: 3 APIs**

### 7.4 Receipt Generation

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/orders/{order_id}/receipt` | Generate receipt for order (plain text format for receipt printer, default). Optional parameters: `format=text|html`, `printer_width=58|80|112` (mm), `language=en|fr|zh`. Default: `format=text`, uses store's `receipt_printer_width` if `printer_width` not specified | Customer/Cashier/Admin |
| GET | `/api/v1/orders/{order_id}/receipt?format=html` | Generate receipt for order (HTML format for web display). Optional: `language=en|fr|zh` parameter for multi-language receipts | Customer/Cashier/Admin |

**Total: 2 APIs**

**Order Management Subtotal: 12 APIs**

---

## 8. Fulfillment / Preparation APIs (BackOfHouse Portal)

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/fulfillment/queue` | Get prep queue (pending orders, with filters: status, assigned user, station) | BackOfHouse |
| GET | `/api/v1/fulfillment/tasks/{task_id}` | Get fulfillment task details | BackOfHouse |
| POST | `/api/v1/orders/{order_id}/fulfillment/start` | Mark order as "working" (start preparing, auto-assign to current user, order status → Preparing) | BackOfHouse |
| PUT | `/api/v1/fulfillment/tasks/{task_id}/assign` | Reassign task to different user (optional) | BackOfHouse |
| PUT | `/api/v1/fulfillment/tasks/{task_id}/ready` | Mark order as ready for pickup | BackOfHouse |
| PUT | `/api/v1/fulfillment/tasks/{task_id}/complete` | Mark order as completed | BackOfHouse |
| PUT | `/api/v1/fulfillment/tasks/{task_id}/cancel` | Cancel fulfillment task | BackOfHouse |

**Total: 7 APIs**

---

## 9. Payment Management APIs

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| POST | `/api/v1/orders/{order_id}/payments` | Record payment (status, method, amount). Order status automatically changes to "Paid" when payment is processed | Cashier/Admin |
| GET | `/api/v1/orders/{order_id}/payments` | Get payment history for order | Cashier/Admin |
| PUT | `/api/v1/payments/{payment_id}` | Update payment (void, refund) | Admin |
| GET | `/api/v1/payments/{payment_id}` | Get payment details | Cashier/Admin |
| POST | `/api/v1/payments/{payment_id}/refund` | Process refund (full or partial, requires reason) | Cashier/Admin |
| POST | `/api/v1/payments/{payment_id}/void` | Void payment (requires reason) | Cashier/Admin |

**Total: 6 APIs**

---

## 10. BackOfHouse (stock) Management APIs (Admin)

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/backofhouse/items` | List BOH/stock items (with filters: store, product) | Admin |
| GET | `/api/v1/backofhouse/items/{item_id}` | Get BOH item details | Admin |
| PUT | `/api/v1/backofhouse/items/{item_id}` | Update BOH item (on_hand_qty, reorder_level) | Admin |
| POST | `/api/v1/backofhouse/items/{item_id}/adjust` | Record BOH adjustment (movement) | Admin |
| GET | `/api/v1/backofhouse/movements` | List BOH movements (with filters: product, date range) | Admin |
| GET | `/api/v1/backofhouse/products/{product_id}/stock` | Get product stock status | Admin/Cashier |

**Total: 6 APIs**

---

## 11. Reporting APIs (Admin)

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/v1/reports/orders/summary` | Order summary report (date range, filters) | Admin |
| GET | `/api/v1/reports/orders/daily` | Daily order report | Admin |
| GET | `/api/v1/reports/sales` | Sales report (revenue, tax, discounts) | Admin |
| POST | `/api/v1/reports/export` | Export report (format TBD: CSV, PDF, etc.) | Admin |

**Total: 4 APIs**

---

## Summary

| Category | API Count |
|----------|-----------|
| Authentication & Authorization | 5 |
| Store Management | 17 |
| User & Role Management | 10 |
| Catalog Management | 39 |
| Discount Management | 6 |
| Table / QR Management | 9 |
| Order Management | 14 |
| Fulfillment / Preparation | 7 |
| Payment Management | 6 |
| BackOfHouse (stock) Management | 6 |
| Reporting | 4 |
| **TOTAL** | **117 APIs** |

---

## Notes

1. **API Versioning**: All APIs should be versioned (e.g., `/api/v1/...`) to support future changes.

2. **Authentication**: Most endpoints require authentication. Public endpoints are marked; others assume authenticated requests with appropriate role-based authorization.

3. **Error Handling**: All APIs should return consistent error responses (status codes, error messages).

4. **Pagination**: List endpoints should support pagination (page, limit, offset).

6. **Filtering & Sorting**: List endpoints should support common filters (store, date range, status) and sorting.

7. **Idempotency**: Critical operations (e.g., order creation, payment recording) should support idempotency keys where applicable.

8. **Rate Limiting**: Public endpoints (QR resolution, customer ordering) should have rate limiting.

9. **Data Validation**: All input data should be validated server-side before processing.

10. **Audit Trail**: Critical operations (order creation, status changes, payment recording) should be logged to audit_logs.

11. **Future Pro Features**: Some endpoints may need to be extended for Pro features (e.g., payment processing, membership), but Standard should work without them.

---

## API Response Format Standardization

All API endpoints follow a consistent response format for both success and error cases.

### Success Response Format

**Single Resource (GET by ID, POST, PUT):**
```json
{
  "data": {
    // Resource data object
  },
  "message": "Optional success message" // Optional, typically omitted
}
```

**List Resources (GET list):**
```json
{
  "data": [
    // Array of resource objects
  ],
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

**No Content (DELETE, some PUT operations):**
- HTTP 204 No Content (no response body)
- Or HTTP 200 with simple success message:
```json
{
  "message": "Resource deleted successfully"
}
```

### Error Response Format

All errors follow a consistent format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      // Optional: Additional error details
      // For validation errors, may include field-level errors
    }
  }
}
```

### HTTP Status Codes

Standard HTTP status codes are used:

- **200 OK**: Successful GET, PUT, POST (with response body)
- **201 Created**: Successful POST that creates a new resource
- **204 No Content**: Successful DELETE or PUT with no response body
- **400 Bad Request**: Invalid request data, validation errors
- **401 Unauthorized**: Missing or invalid authentication token
- **403 Forbidden**: Authenticated but insufficient permissions
- **404 Not Found**: Resource not found
- **409 Conflict**: Resource conflict (e.g., duplicate entry, concurrent modification)
- **422 Unprocessable Entity**: Validation errors (alternative to 400 for detailed validation)
- **429 Too Many Requests**: Rate limit exceeded
- **500 Internal Server Error**: Server error

### Validation Error Format

For validation errors (400 or 422), the `details` field contains field-level errors:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "details": {
      "field_name": ["Error message for this field"],
      "another_field": ["Error message 1", "Error message 2"]
    }
  }
}
```

### Common Error Codes

- `VALIDATION_ERROR`: Input validation failed
- `NOT_FOUND`: Resource not found
- `UNAUTHORIZED`: Authentication required
- `FORBIDDEN`: Insufficient permissions
- `DUPLICATE_ENTRY`: Resource already exists
- `CONCURRENT_MODIFICATION`: Resource was modified by another user
- `RATE_LIMIT_EXCEEDED`: Too many requests
- `STORE_CLOSED`: Store is currently closed
- `INVALID_STATUS_TRANSITION`: Invalid order/status transition
- `INSUFFICIENT_STOCK`: Product out of stock
- `INTERNAL_ERROR`: Server error

---

## Pagination Details

All list endpoints (GET endpoints that return arrays) support pagination.

### Pagination Parameters

- **page** (integer, default: 1): Page number (1-based)
- **limit** (integer, default: 20, max: 100): Number of items per page
- **offset** (integer, optional): Alternative to page (0-based). If provided, overrides `page` parameter.

### Pagination Strategy

**Offset-based pagination** is used (simple and sufficient for Standard version):
- Use `page` and `limit` parameters
- Calculate offset: `offset = (page - 1) * limit`
- Suitable for most use cases (orders, products, users, etc.)

**Note**: Cursor-based pagination may be considered for Pro version if performance becomes an issue with large datasets.

### Pagination Response Format

List endpoints return pagination metadata in the response:

```json
{
  "data": [
    // Array of resources
  ],
  "pagination": {
    "page": 1,           // Current page number
    "limit": 20,         // Items per page
    "total": 100,        // Total number of items
    "total_pages": 5,    // Total number of pages
    "has_next": true,    // Whether there is a next page
    "has_prev": false    // Whether there is a previous page
  }
}
```

### Default Values

- **Default page size**: 20 items per page
- **Maximum page size**: 100 items per page (requests exceeding this will be capped at 100)
- **Minimum page size**: 1 item per page

### Example Requests

```
GET /api/v1/products?page=1&limit=20
GET /api/v1/orders?page=2&limit=50
GET /api/v1/users?limit=10  # page defaults to 1
GET /api/v1/products?page=1  # limit defaults to 20
```

### Sorting

List endpoints support sorting via `sort` parameter:
- Format: `sort=field_name` (ascending) or `sort=-field_name` (descending)
- Multiple fields: `sort=field1,-field2` (sort by field1 ascending, then field2 descending)
- Default sort: Usually by `created_at` descending (newest first) or `id` descending

Example:
```
GET /api/v1/products?sort=name              # Sort by name ascending
GET /api/v1/orders?sort=-created_at         # Sort by created_at descending
GET /api/v1/products?sort=category_id,name  # Sort by category, then name
```

---

## Open Questions (To Resolve During Implementation)

- Exact request/response payload structures for each endpoint (detailed field specifications).
- Filtering syntax (query parameters vs request body) - recommended: query parameters for simple filters.
- Whether to use REST, GraphQL, or hybrid approach - **Decision**: REST (as specified).
- WebSocket/real-time updates for order status changes (optional for Standard).

