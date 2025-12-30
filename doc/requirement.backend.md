## MiniStore — Backend & Database Requirements (High Level)

### 1) Purpose
This document defines the **high-level backend scope** for MiniStore Standard (Phase 1), including the **core data model** needed to support Admin, Customer Order, Cashier, and Inventory/Process portals.

### 2) Technology Constraints
- **Backend**: Python (API-first)
- **Database**: must support **MySQL** and **Microsoft SQL Server (MSSQL)**
  - Prefer portable SQL and avoid vendor-specific features unless abstracted.
  - Use a migrations approach that works for both engines (tooling choice TBD).

### 2.2) Database Connection Configuration
For initial development and setup, the following database connection details are configured:

**Microsoft SQL Server (MSSQL) - Primary Database:**
- **Server**: `localhost:1433`
- **Database Name**: `MiniStore`
- **Username**: `sa`
- **Password**: `Admin123`
- **Connection String Format**: `mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?driver=ODBC+Driver+17+for+SQL+Server`

**Note**: 
- These credentials are for **development environment** only.
- For production deployments, database credentials should be stored in environment variables or secure configuration management systems.
- Connection strings should be configurable via environment variables (e.g., `DATABASE_URL`) to support different environments (development, staging, production).
- The backend should support both MySQL and MSSQL connection configurations, with the database type determined by the connection string or configuration setting.

### 2.3) Environment Variables & Configuration
Backend configuration should be managed via environment variables for flexibility across environments. A simple `.env` file can be used for local development.

#### Required Environment Variables:
- **Database Configuration**:
  - `DATABASE_URL` - Database connection string (e.g., `mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?driver=ODBC+Driver+17+for+SQL+Server`)
  - `DB_TYPE` - Database type: `mssql` or `mysql` (optional, can be inferred from connection string)

- **API Configuration**:
  - `API_HOST` - API server host (default: `0.0.0.0`)
  - `API_PORT` - API server port (default: `8000`)
  - `API_BASE_URL` - Base URL for API (default: `http://localhost:8000`)

- **Authentication & Security**:
  - `JWT_SECRET_KEY` - Secret key for JWT token signing (required, must be strong random string)
  - `JWT_ALGORITHM` - JWT algorithm (default: `HS256`)
  - `ACCESS_TOKEN_EXPIRE_MINUTES` - Access token expiration time in minutes (default: `30`)
  - `REFRESH_TOKEN_EXPIRE_DAYS` - Refresh token expiration time in days (default: `7`)

- **File Storage**:
  - `UPLOAD_DIR` - Base directory for file uploads (default: `./uploads`)
  - `MAX_FILE_SIZE_MB` - Maximum file upload size in MB (default: `5`)

- **CORS Configuration**:
  - `CORS_ORIGINS` - Comma-separated list of allowed origins (default: `http://localhost:3000,http://localhost:3001,http://localhost:3002,http://localhost:3003` for frontend portals)

- **Environment**:
  - `ENVIRONMENT` - Environment name: `development`, `staging`, or `production` (default: `development`)
  - `DEBUG` - Enable debug mode (default: `False` in production)

#### Example `.env` File (Development):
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
```

#### Configuration Loading:
- Use `python-dotenv` library to load `.env` file in development
- Use environment variables directly in production (set via deployment platform)
- Validate required environment variables on application startup
- Provide sensible defaults for optional variables

### 2.4) Development Setup Requirements
To set up the development environment, the following tools and versions are required:

#### Backend Requirements:
- **Python**: Version 3.10 or higher (3.11+ recommended)
- **Package Manager**: `pip` (comes with Python)
- **Virtual Environment**: Use `venv` (built-in) or `virtualenv` for Python dependency isolation
- **Database**: 
  - Microsoft SQL Server (for MSSQL development) - SQL Server 2019 or later, or SQL Server Express
  - MySQL 8.0+ (optional, for MySQL development)
- **ODBC Driver**: For MSSQL connection, install "ODBC Driver 17 for SQL Server" (or later version)

#### Frontend Requirements:
- **Node.js**: Version 18.x or higher (LTS version recommended)
- **Package Manager**: `npm` (comes with Node.js) or `yarn` or `pnpm` (developer choice)

#### Development Tools (Recommended):
- **Code Editor**: VS Code, PyCharm, or any preferred IDE
- **API Testing**: Postman, Insomnia, or use FastAPI's built-in Swagger UI (`http://localhost:8000/docs`)
- **Database Client**: SQL Server Management Studio (SSMS), Azure Data Studio, or DBeaver

#### Installation Steps (Simple):
1. **Clone repository** (when available)
2. **Backend Setup**:
   ```bash
   cd src/backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Frontend Setup** (for each portal):
   ```bash
   cd src/frontend/admin  # or cashier, inventory
   npm install
   ```
4. **Database Setup**:
   - Create database `MiniStore` in SQL Server
   - Run migrations: `alembic upgrade head`
   - Run seed scripts: `python scripts/seed_data.py`
5. **Run Backend**:
   ```bash
   cd src/backend
   uvicorn api.main:app --reload --port 8000
   ```
6. **Run Frontend** (for each portal):
   ```bash
   cd src/frontend/admin  # or cashier, inventory
   npm start  # or npm run dev
   ```

### 2.5) Initial Setup & Bootstrap Data
When the system is first installed, it needs initial data to be functional. This is handled via database seed scripts.

#### Seed Data Requirements:
1. **Default Store**:
   - Create one default store with basic settings
   - Store name: "My Store" (can be changed by admin)
   - Default timezone, currency, tax rate (0.00)
   - Default language: English

2. **Default Roles**:
   - **Admin**: Full system access
   - **Cashier**: Order creation, payment processing, refunds
   - **Inventory Staff**: Fulfillment/preparation workflow

3. **Initial Admin User**:
   - Create first admin user for initial login
   - Email/username: `admin@ministore.local` (or configurable)
   - Password: `admin123` (must be changed on first login - implementation TBD)
   - Assign Admin role
   - **Security Note**: Default password should be changed immediately after first login

4. **Default Store Hours**:
   - Set default store hours (e.g., Monday-Friday: 9:00-17:00, Saturday: 10:00-16:00, Sunday: closed)
   - Can be modified by admin after setup

#### Seed Script Organization:
- **Location**: `src/backend/db/scripts/seed_data.py` (or similar)
- **Idempotent**: Scripts should be safe to run multiple times (check if data exists before creating)
- **Environment-aware**: Can skip seed data in production (use environment variable flag)
- **Manual Execution**: Run manually after database migrations: `python scripts/seed_data.py`

#### Bootstrap Workflow:
1. Database created (manually or via script)
2. Run Alembic migrations: `alembic upgrade head` (creates all tables)
3. Run seed script: `python scripts/seed_data.py` (creates default store, roles, admin user)
4. Admin logs in with default credentials
5. Admin changes password and configures store settings

### 2.6) Additional Configuration

#### Logging Configuration:
- **Log Level**: Configurable via environment variable `LOG_LEVEL` (default: `INFO` in production, `DEBUG` in development)
- **Log Format**: Structured logging (JSON format recommended for production)
- **Log Output**: 
  - Console output for development
  - File logging for production (optional, configurable)
- **Log Files**: Store in `logs/` directory (if file logging enabled)
- **Log Rotation**: Use Python's `logging.handlers.RotatingFileHandler` for log file rotation

#### Error Handling:
- **Error Responses**: Consistent error response format across all APIs
- **Error Logging**: Log all errors with stack traces (in development) or sanitized messages (in production)
- **Error Tracking**: Optional integration with error tracking service (e.g., Sentry) for production

#### Rate Limiting:
- **Public APIs**: Apply rate limiting to public endpoints (QR resolution, customer ordering)
  - Default: 100 requests per minute per IP address
  - Configurable via environment variable `RATE_LIMIT_PER_MINUTE`
- **Authenticated APIs**: Higher limits for authenticated users (e.g., 1000 requests per minute)
- **Implementation**: Use FastAPI middleware or library (e.g., `slowapi`)

#### Timezone Handling:
- **Server Timezone**: Backend server should use UTC for internal operations
- **Store Timezone**: Each store has its own timezone (`stores.timezone` field)
- **Display**: Convert to store timezone when displaying times to users
- **Validation**: Use store timezone for store hours validation

### 2.7) Security Configuration

#### Password Requirements:
- **Minimum Length**: 8 characters
- **Complexity**: At least one uppercase letter, one lowercase letter, one number (recommended, can be configurable)
- **Hashing**: Use bcrypt with appropriate cost factor (default: 12 rounds)
- **Password Reset**: Future feature (not in Standard Phase 1)

#### Session & Token Security:
- **JWT Tokens**: Use secure, random `JWT_SECRET_KEY` (minimum 32 characters)
- **Token Storage**: Frontend should store tokens securely (httpOnly cookies recommended, or localStorage with XSS protection)
- **Token Refresh**: Implement refresh token rotation for security
- **Session Timeout**: Access tokens expire after 30 minutes (configurable)
- **Logout**: Invalidate tokens on logout (optional token blacklist for enhanced security)

#### API Security:
- **HTTPS**: Required in production (use reverse proxy like nginx)
- **CORS**: Configure allowed origins (restrict to known frontend URLs)
- **Input Validation**: Validate all input data (Pydantic models in FastAPI)
- **SQL Injection Prevention**: Use ORM (SQLAlchemy) to prevent SQL injection
- **XSS Protection**: Sanitize user input, especially for display in receipts/UI

#### File Upload Security:
- **File Type Validation**: Only allow image formats (JPEG, PNG, WebP)
- **File Size Limits**: Enforce maximum file size (5MB default)
- **Filename Sanitization**: Sanitize uploaded filenames to prevent path traversal
- **Virus Scanning**: Optional, can be added later for production

#### Audit Trail:
- **Logging**: Log all critical operations (order creation, payment processing, refunds, user management)
- **Audit Logs Table**: Store audit logs in `audit_logs` table
- **Information Logged**: User, action, entity, timestamp, IP address (if available)

### 2.1) Recommended Framework Stack
Based on project requirements (API-first, dual database support, comprehensive testing, multi-store architecture), the following stack is recommended:

#### Primary Recommendation: **FastAPI**
**FastAPI** is the recommended web framework for this project because:
- **Modern & Fast**: Built on modern Python async/await, high performance (comparable to Node.js/Go)
- **API-First Design**: Excellent for REST API development with automatic OpenAPI/Swagger documentation
- **Type Safety**: Built-in Pydantic validation and type hints reduce bugs and improve code quality
- **Automatic Documentation**: Generates interactive API docs (Swagger UI) automatically
- **Great Testing Support**: Works seamlessly with pytest, easy to test async endpoints
- **Dependency Injection**: Built-in DI system for clean architecture
- **Active Development**: Modern, actively maintained, growing ecosystem

#### ORM: **SQLAlchemy 2.0+**
**SQLAlchemy** is the recommended ORM because:
- **Dual Database Support**: Excellent support for both MySQL and MSSQL with portable queries
- **Mature & Stable**: Industry standard, well-documented, battle-tested
- **Type Safety**: SQLAlchemy 2.0+ has excellent type hints support
- **Flexibility**: Can write raw SQL when needed, supports complex queries
- **Migration Tool**: Works with Alembic for database migrations

#### Database Migrations: **Alembic**
**Alembic** (SQLAlchemy's migration tool):
- Works with both MySQL and MSSQL
- Version-controlled schema changes
- Can generate migrations automatically from model changes
- Supports data migrations

#### Testing Framework: **pytest**
**pytest** (already specified in testing requirements):
- Industry standard for Python testing
- Excellent FastAPI integration
- Rich plugin ecosystem (pytest-cov, pytest-asyncio, pytest-mock)
- Great for async code testing

#### Additional Recommended Libraries:
- **Pydantic**: Data validation and settings management (comes with FastAPI)
- **python-jose**: JWT token handling for authentication
- **passlib**: Password hashing (bcrypt)
- **httpx**: For API testing (async HTTP client)
- **python-multipart**: For file uploads (if needed for logo/theme)
- **weasyprint** or **reportlab**: For PDF receipt generation (weasyprint recommended for HTML-to-PDF conversion)
- **Jinja2**: For HTML receipt templates (comes with FastAPI, but may need explicit dependency)

#### Alternative Consideration: **Django REST Framework**
If team has strong Django experience, **Django REST Framework (DRF)** is a viable alternative:
- **Pros**: Mature ecosystem, built-in admin panel, excellent ORM, batteries included
- **Cons**: Heavier framework, less modern async support, more opinionated structure
- **Best for**: Teams already familiar with Django, need admin panel quickly

#### Why FastAPI over Django for This Project:
1. **API-First**: FastAPI is designed specifically for APIs; Django is more full-stack
2. **Performance**: FastAPI's async support provides better performance for I/O-bound operations
3. **Modern Python**: Better type hints and async/await support
4. **Automatic Docs**: Built-in OpenAPI docs help with frontend integration
5. **Lightweight**: Less overhead, easier to understand for new team members
6. **Testing**: Simpler test setup for API endpoints

#### Project Structure Recommendation:
```
src/backend/
├── api/                    # FastAPI application
│   ├── main.py            # FastAPI app entry point
│   ├── routes/            # API route handlers
│   │   ├── auth.py
│   │   ├── products.py
│   │   ├── orders.py
│   │   └── ...
│   ├── dependencies.py    # Dependency injection
│   ├── middleware.py      # Custom middleware
│   └── config.py          # Configuration
├── domain/                 # Business logic
│   ├── models/           # SQLAlchemy models
│   ├── services/         # Business logic services
│   └── schemas/          # Pydantic schemas
├── db/                    # Database layer
│   ├── session.py        # Database session management
│   └── migrations/       # Alembic migrations
└── tests/                 # Test project (separate)
    ├── unit/
    ├── integration/
    └── api/
```

#### Decision Criteria Summary:
| Requirement | FastAPI | Django REST Framework |
|-------------|---------|----------------------|
| API-First | ✅ Excellent | ✅ Good |
| Performance | ✅ High (async) | ⚠️ Good (sync) |
| Type Safety | ✅ Excellent | ⚠️ Good |
| Testing | ✅ Excellent | ✅ Good |
| Dual DB Support | ✅ Via SQLAlchemy | ✅ Via Django ORM |
| Learning Curve | ✅ Moderate | ⚠️ Steeper |
| Documentation | ✅ Auto-generated | ⚠️ Manual |
| Ecosystem | ✅ Growing | ✅ Mature |

**Final Recommendation**: **FastAPI + SQLAlchemy + Alembic + pytest** for optimal balance of modern Python practices, performance, type safety, and maintainability.

### 3) Backend Responsibilities (Standard)
- Provide secure APIs for all portals.
- Enforce business rules (pricing, discounts, tax calculation, order state transitions, store hours validation).
- Persist and query all operational data (products, orders, fulfillment, taxes, store hours).
- Maintain auditability for critical actions.
- Provide basic reporting endpoints (order summaries; details TBD).
- **Order number generation**: Generate unique, human-readable order numbers using format `ORD-yyyy-MM-dd-HH-mm-ss-XX` (timestamp + 2-digit random number).
- **Receipt generation**: Generate receipts for orders in HTML (for display) and PDF (for printing), including order details, tax breakdown, and payment information.
- **Store hours validation**: Validate that orders can only be placed during configured operating hours (configurable enforcement).
- **Product image management**: Handle image uploads, storage, and serving for products.
- **Multi-language management**: Store and serve translations for products, categories, modifiers, discounts, and UI labels. Support language switching in all portals.
- **Branding asset management**: Handle uploads, storage, and serving for store icon, logo, and background images.
- **Theme management**: Store and serve theme configuration (colors, fonts) for customer-facing portals.
- **Refund/void processing**: Process refunds (full/partial) and void payments with proper authorization, reason tracking, and audit logging.
- **Testing**: Maintain comprehensive test coverage (100% API coverage, >95% unit test coverage) with separate test project and build-time coverage reporting.

### 4) Core Domain Concepts (Standard)
- **Store**: logical business unit (**multi-store ready from day 1**, while still supporting a single-store deployment).
- **User & Role**: authentication + authorization.
- **Catalog**: products, categories, pricing, availability.
- **Multi-language support**: translations for products, categories, modifiers, discounts, and store UI labels. **Supported languages**: English (default), French, Chinese.
- **Menu modifiers (simple)**: basic product options (e.g., size/milk) and per-item notes (restaurant/coffee friendly).
- **In-store self-ordering (3 types)**:
  - **Table-based** (dine-in): scan a **QR/barcode** or enter a **table number** to link an order to a table. **Note**: Tables must be created/defined by admin before customers can use them.
  - **Email-based** (takeout / online-ready): enter an email address to identify the customer/order context.
  - **Walk-in / Counter purchase**: customer places order in-store without table or email. Order is linked only to store (no table_id, no customer_email required). This is for immediate pickup orders at the counter.
- **Taxes**: simple percentage tax rate per store (0 = no tax, set value = apply that percentage to orders).
- **Discounts**: basic discount rules (details TBD).
- **Orders**: order header + line items + lifecycle states.
- **Fulfillment**: preparation workflow and "ready for pickup".
- **Inventory (basic)**: availability and simple stock tracking (depth can be minimal in Standard).

### 4.1 Decisions for Standard (Phase 1)
- **Multi-store ready**: the schema includes `store_id` on core tables; a single-store deployment can use one store row.
- **Simple modifiers included**: Standard supports product options and capturing chosen options on order items.
- **Table QR included**: Standard supports resolving a scanned QR/barcode into `(store, table)` context for dine-in ordering.
- **Self-order identity included**:
  - dine-in: `(store, table)` via QR or table number (table must exist in `dining_tables`)
  - takeaway: `(store, customer_email)`
  - walk-in/counter: `(store)` only (no table_id, no customer_email required)

### 5) Data Model (High-Level DB Structure)
Below is a suggested table set for Standard. Names/columns can be adjusted later; the key is **coverage** and **relationships**.

#### 5.1 Tenancy / Store
- **stores**
  - `id`, `name`, `timezone`, `currency`, `tax_rate` (decimal, e.g., 0.10 for 10%, 0.00 for no tax), 
    `is_open` (boolean; quick open/close toggle),
    `default_language` (default: 'en'; supported: 'en'=English, 'fr'=French, 'zh'=Chinese),
    `supported_languages` (JSON array; e.g., ['en', 'fr', 'zh']),
    `receipt_printer_width` (nullable; receipt printer width in mm: 58 for 2", 80 for 3", 112 for 4"; default: 80 for 3"),
    `address` (nullable; store physical address),
    `phone` (nullable; store phone number),
    `email` (nullable; store email address),
    `icon_url` (nullable; store icon/favicon URL),
    `logo_url` (nullable; store logo URL),
    `background_image_url` (nullable; background picture URL),
    `theme_primary_color` (nullable; hex color code, e.g., #FF5733),
    `theme_secondary_color` (nullable; hex color code),
    `theme_text_color` (nullable; hex color code),
    `theme_font_family` (nullable; font family name),
    `theme_font_size` (nullable; small/medium/large),
    `created_at`, `updated_at`

- **store_hours** (operating hours configuration)
  - `id`, `store_id`, `day_of_week` (0=Monday, 6=Sunday), `open_time`, `close_time`, 
    `is_closed` (boolean; closed all day), `created_at`, `updated_at`

Notes:
- Store hours define when the store is open for business.
- System should validate that orders can only be placed during operating hours (if enforcement is enabled).
- `is_open` on stores table provides a quick override to close store immediately (emergency closure).

**Branding Assets:**
- `icon_url`: Store icon/favicon (small icon for browser tab, typically 32x32 or 16x16 pixels)
- `logo_url`: Store logo (main logo for customer portal, receipts)
- `background_image_url`: Background picture for customer portal display
- All branding assets are uploaded via file upload endpoints and stored on backend server's local filesystem
- Files stored in `uploads/branding/` directory structure (see File Storage section above)
- URLs point to stored assets that are served by backend static file endpoint

**Contact Information:**
- `address`: Store physical address (nullable; displayed on receipts and customer portal)
- `phone`: Store phone number (nullable; displayed on receipts and customer portal)
- `email`: Store email address (nullable; displayed on receipts and customer portal)

**Theme Settings:**
- `theme_primary_color`: Primary brand color (hex code, e.g., #FF5733)
- `theme_secondary_color`: Secondary brand color (hex code)
- `theme_text_color`: Text color for readability (hex code)
- `theme_font_family`: Font family name (from predefined list or custom)
- `theme_font_size`: Base font size (small/medium/large)
- Theme settings are stored as strings/JSON and applied to customer-facing portals

#### 5.1.1 Store Tables / Areas (for dine-in)
- **dining_tables**
  - `id`, `store_id`, `name_or_number`, `area` (nullable), `capacity` (nullable), `is_active`,
    `created_at`, `updated_at`

**Important**: Tables must be created/defined by admin before customers can use them for ordering. A table must exist in `dining_tables` before:
- A QR code can be generated/linked to it
- Customers can enter the table number to place orders
- Orders can reference it via `table_id`

- **table_qr_codes** (or "table_links")
  - `id`, `store_id`, `table_id` (nullable if QR links only to store), `code` (unique),
    `is_active`, `rotates_at` (nullable), `created_at`, `updated_at`

Notes:
- The QR/barcode should encode a **non-guessable** `code` (or short link) that resolves server-side.
- Optional rotation (`rotates_at`) can limit reuse if desired.
- `table_id` must reference an existing row in `dining_tables` (foreign key constraint).

#### 5.2 Users / Roles (RBAC)
- **users**
  - `id`, `store_id`, `email` (or username), `display_name`, `password_hash` (if local auth),
    `status` (active/disabled), `created_at`, `updated_at`
- **roles**
  - `id`, `store_id`, `name` (Admin/Cashier/InventoryStaff), `created_at`
- **user_roles**
  - `user_id`, `role_id` (many-to-many)

Notes:
- Exact auth mechanism (local auth vs external) is TBD; the model should support either.

#### 5.3 Catalog (Products)
- **categories**
  - `id`, `store_id`, `name` (default language, typically English), `sort_order`, `is_active`, `created_at`, `updated_at`

- **category_translations** (multi-language support)
  - `id`, `store_id`, `category_id`, `language_code` ('en', 'fr', 'zh'), `name`, `created_at`, `updated_at`
  - Unique constraint: `(category_id, language_code)`

- **products**
  - `id`, `store_id`, `category_id` (nullable), `sku` (optional), `name` (default language, typically English), `description` (default language), `base_price`, `is_active`, `image_url` (required for customer-facing products), `created_at`, `updated_at`

- **product_translations** (multi-language support)
  - `id`, `store_id`, `product_id`, `language_code` ('en', 'fr', 'zh'), `name`, `description` (nullable), `created_at`, `updated_at`
  - Unique constraint: `(product_id, language_code)`

Notes:
- **Product images**: `image_url` should point to uploaded image file. Images are required for products that customers can order (improves ordering experience).
- **File Storage**: All files (product images, store branding assets) are stored on the backend server's local filesystem.
  - **Storage Path**: Files stored in `src/backend/uploads/` directory (or configurable via environment variable).
  - **Directory Structure**:
    - `uploads/products/` - Product images
    - `uploads/branding/icon/` - Store icons
    - `uploads/branding/logo/` - Store logos
    - `uploads/branding/background/` - Background images
  - **File Serving**: Backend serves files via static file endpoint (e.g., `/api/v1/files/products/{filename}` or `/uploads/products/{filename}`).
  - **URL Format**: `image_url` stores relative path (e.g., `/uploads/products/abc123.jpg`) or full URL (e.g., `http://localhost:8000/uploads/products/abc123.jpg`).
  - **File Naming**: Use UUID or timestamp-based filenames to avoid conflicts (e.g., `{uuid}.jpg`).
- **Image Upload Process**: 
  1. Admin uploads image file via API endpoint
  2. Backend validates file (format, size)
  3. Backend saves file to local filesystem
  4. Backend returns URL/path to store in database
- **Supported Formats**: JPEG, PNG, WebP (recommended).
- **File Size Limits**: 
  - Product images: Max 2MB per file
  - Branding assets: Max 5MB per file (logos/backgrounds may be larger)
- **Image Optimization**: Optional auto-resize to standard dimensions (e.g., product images: 800x600px max, thumbnails: 200x200px).

##### Product options / modifiers (Standard)
- **product_options** (modifiers group; e.g., Size, Milk)
  - `id`, `store_id`, `product_id`, `name` (default language), `selection_type` (single/multi), `is_required`,
    `min_select`, `max_select`, `sort_order`, `created_at`, `updated_at`

- **product_option_translations** (multi-language support)
  - `id`, `store_id`, `option_id`, `language_code` ('en', 'fr', 'zh'), `name`, `created_at`, `updated_at`
  - Unique constraint: `(option_id, language_code)`

- **product_option_values** (modifier choices; e.g., Large, Oat Milk)
  - `id`, `store_id`, `option_id`, `name` (default language), `price_delta`, `is_active`, `sort_order`, `created_at`, `updated_at`

- **product_option_value_translations** (multi-language support)
  - `id`, `store_id`, `value_id`, `language_code` ('en', 'fr', 'zh'), `name`, `created_at`, `updated_at`
  - Unique constraint: `(value_id, language_code)`

#### 5.4 Discounts (Standard-basic)
- **discounts**
  - `id`, `store_id`, `name` (default language), `type` (percent/fixed), `value`, `is_active`,
    `start_at` (nullable), `end_at` (nullable), `created_at`, `updated_at`

- **discount_translations** (multi-language support)
  - `id`, `store_id`, `discount_id`, `language_code` ('en', 'fr', 'zh'), `name`, `created_at`, `updated_at`
  - Unique constraint: `(discount_id, language_code)`

- **ui_label_translations** (multi-language support for frontend UI labels/buttons)
  - `id`, `store_id`, `label_key` (string; e.g., 'button.add_to_cart', 'label.total', 'message.order_placed'), `language_code` ('en', 'fr', 'zh'), `label_value` (string; translated text), `created_at`, `updated_at`
  - Unique constraint: `(store_id, label_key, language_code)`
  - Index on `(store_id, language_code)` for efficient retrieval

- **discount_targets** (optional; to limit discount scope)
  - `discount_id`, `target_type` (product/category/order), `target_id` (nullable for order-wide)

**Discount Validation & Expiration Handling**:
- **Validation at Order Creation**: Discount validity is checked **at the moment the order is created** (when `POST /api/v1/orders` is called). This ensures that discounts cannot be applied if they have expired or become inactive between when the customer/cashier added items to the cart and when the order is submitted.
- **Validation Rules**: When applying a discount to an order, the system must verify:
  1. Discount is active (`is_active = true`)
  2. Discount is within valid date range (if `start_at` is set, current time >= `start_at`; if `end_at` is set, current time <= `end_at`)
  3. Discount matches product/category scope (if `discount_targets` are defined)
  4. Discount value is valid (`value > 0`)
- **Expiration During Order Creation**: If a discount expires while an order is being created (e.g., customer has cart open, discount expires at midnight, then they submit order), the discount will be **rejected** and the order creation will fail with an appropriate error message (e.g., "Discount has expired").
- **Discount Locking**: Once an order is successfully created with a discount, the discount amount is **locked** on the order (`orders.discount_amount`). Even if the discount expires or becomes inactive after order creation, the order's discount amount remains unchanged. This ensures order integrity and prevents retroactive changes to completed orders.
- **Error Handling**: If discount validation fails during order creation, the API should return a clear error message indicating why the discount cannot be applied (e.g., "Discount has expired", "Discount is not active", "Discount is not valid for selected products").

#### 5.5 Orders
- **orders**
  - `id`, `store_id`, `order_number` (human readable, format: `ORD-yyyy-MM-dd-HH-mm-ss-XX` where XX is 2-digit random number), `source` (customer/cashier),
    `order_type` (pickup/takeaway/dine-in/walk-in), `status`,
    `table_id` (nullable; set for dine-in QR/table ordering; must reference existing `dining_tables.id` if provided),
    `customer_name` (nullable), `customer_phone` (nullable),
    `customer_email` (nullable; used for takeaway / online-ready identification),
    `notes` (nullable),
    `subtotal_amount`, `discount_amount`, `tax_amount`, `total_amount`,
    `promised_ready_at` (nullable),
    `created_at`, `updated_at`

**Order Creation Workflow (Standard)**:
- **Customer Portal**: Cart is maintained in frontend (browser session/memory). When customer submits order, entire cart is sent to `POST /api/v1/orders` as a single request with all items. No backend cart persistence required.
- **Cashier Portal**: Can create order with all items at once, or add items incrementally using order item APIs (if order modification is allowed in current status).
- **Order Items**: All order items are included in the initial order creation request. Items can be added/removed later only if order is in a modifiable status: **New**, **Preparing**, or **Pending for Bill**. Orders cannot be modified when status is **Paid**, **Completed**, or **Cancelled**.
- **Discount Validation**: When creating an order with discounts, the system validates discount eligibility at order creation time. If a discount has expired or become inactive between cart creation and order submission, the discount will be rejected and order creation will fail with an appropriate error. See **Discount Validation & Expiration Handling** in section 5.4 for details.

**Order Number Format**:
- Format: `ORD-yyyy-MM-dd-HH-mm-ss-XX`
  - `ORD-` prefix (fixed)
  - `yyyy-MM-dd` date (year-month-day, 4-digit year)
  - `HH-mm-ss` time (24-hour format: hour-minute-second, zero-padded)
  - `XX` 2-digit random number (00-99) to ensure uniqueness
- Example: `ORD-2024-01-15-14-30-25-42`
- Generation: Order number is generated automatically when order is created, using the order's `created_at` timestamp
- Uniqueness: The combination of timestamp + 2-digit random number ensures uniqueness (very low collision probability)
- Timezone: Timestamp should use store's local timezone (from `stores.timezone`)

**Order Type Scenarios**:
- **dine-in**: `table_id` is required (must reference existing table), `customer_email` is optional
- **takeaway**: `customer_email` is required, `table_id` is NULL
- **walk-in**: Both `table_id` and `customer_email` are NULL (counter purchase, immediate pickup)
- **pickup**: Similar to walk-in, but may have `customer_email` or `customer_phone` for notification

- **order_items**
  - `id`, `store_id`, `order_id`, `product_id`, `product_name_snapshot`,
    `unit_price`, `quantity`, `line_subtotal`, `line_discount`, `line_tax`, `line_total`,
    `notes` (nullable),
    `prep_station` (nullable; e.g., kitchen/bar),
    `status` (item-level prep status: `pending`/`start_making`/`item_done`/`ready_for_pickup`; default: `pending`),
    `started_at` (nullable; when item preparation started),
    `completed_at` (nullable; when item preparation completed),
    `ready_at` (nullable; when item marked ready for pickup)

##### Selected options / modifiers on order items (Standard)
- **order_item_options**
  - `id`, `store_id`, `order_item_id`, `option_name_snapshot`, `value_name_snapshot`,
    `price_delta`, `quantity` (optional)

#### 5.6 Payments (Standard minimum vs Pro processing)
Standard requires recording **payment state**, even if full payment processing is Pro.
- **payments**
  - `id`, `store_id`, `order_id`,
    `status` (unpaid/paid/voided/refunded-partial/refunded-full),
    `method` (cash/card/other),
    `amount`, `currency`,
    `paid_at` (nullable), `reference` (nullable),
    `refund_reason` (nullable; reason for refund/void),
    `refunded_by_user_id` (nullable; who processed the refund),
    `refunded_at` (nullable),
    `created_at`, `updated_at`

**Refund/Void Workflow (Standard)**:
- **Permissions**: Only Admin and Cashier roles can process refunds/voids.
- **Full refund**: Refund entire payment amount, set status to `refunded-full`, update order status if needed.
- **Partial refund**: Refund portion of payment, set status to `refunded-partial`, record refund amount separately (may need `refund_amount` field or separate refund records).
- **Void**: Cancel payment before completion, set status to `voided`.
- **Required fields**: `refund_reason` must be provided (text field, required for audit).
- **Audit**: All refunds/voids must be logged in `audit_logs` with user, timestamp, reason, and amount.
- **Business rules**: 
  - Can only refund paid payments.
  - Refunded orders should be marked appropriately (order status may need update).
  - Multiple partial refunds allowed (sum cannot exceed original payment amount).

#### 5.7 Fulfillment / Inventory Process
- **fulfillment_tasks** (or "prep queue")
  - `id`, `store_id`, `order_id`, `status` (new/preparing/ready/completed/cancelled),
    `assigned_to_user_id` (nullable; set when order is marked as "working"),
    `started_at` (nullable; when order marked as "working"), `ready_at` (nullable), `completed_at` (nullable),
    `created_at`, `updated_at`
  - **Note**: Fulfillment tasks track order-level workflow. Item-level status is tracked in `order_items.status` field (pending/start_making/item_done/ready_for_pickup).
  - **Workflow**: When user marks order as "working" via `POST /api/v1/orders/{order_id}/fulfillment/start`, system:
    1. Creates/updates fulfillment task
    2. Sets `assigned_to_user_id` to current user
    3. Sets `started_at` timestamp
    4. Updates order status to "Preparing"

#### 5.8 Inventory (Standard-basic)
Inventory in Standard can be minimal (availability + simple stock).
- **inventory_items**
  - `id`, `store_id`, `product_id`, `on_hand_qty`, `reserved_qty`, `reorder_level` (nullable)
- **inventory_movements** (optional but recommended for auditability)
  - `id`, `store_id`, `product_id`, `type` (adjustment/sale/restock),
    `quantity_delta`, `reason` (nullable),
    `order_id` (nullable),
    `created_at`, `created_by_user_id` (nullable)

#### 5.9 Tax Configuration (Standard)
Tax configuration is a simple percentage setting per store.
- **tax_rate** (stored on `stores` table)
  - Add `tax_rate` (decimal, e.g., 0.10 for 10%, 0.00 for no tax) to `stores` table
  - If `tax_rate` is 0 or NULL, no tax is applied to orders
  - If `tax_rate` is set (e.g., 0.10), that percentage is applied to order subtotal after discounts

Notes:
- Tax is calculated on **subtotal after discounts** (order-level or item-level discounts).
- Tax calculation: `tax_amount = (subtotal_amount - discount_amount) * tax_rate`
- Tax amounts are stored on both `orders.tax_amount` (order total) and `order_items.line_tax` (per-item, calculated proportionally).
- Simple and straightforward: one tax rate per store, applied uniformly to all orders.

#### 5.10 Audit Log (Cross-cutting)
- **audit_logs**
  - `id`, `store_id`, `actor_user_id` (nullable),
    `entity_type`, `entity_id`,
    `action` (create/update/delete/status_change),
    `before_json` (nullable), `after_json` (nullable),
    `created_at`, `ip_address` (nullable)

### 6) Key Relationships (Summary)
- `stores` 1—N `users`, `roles`, `products`, `orders`, `store_hours`, etc.
- `stores` 1—N `store_hours` (one record per day of week)
- `users` N—N `roles` via `user_roles`
- `categories` 1—N `products`
- `categories` 1—N `category_translations` (one per language)
- `products` 1—N `product_translations` (one per language)
- `product_options` 1—N `product_option_translations` (one per language)
- `product_option_values` 1—N `product_option_value_translations` (one per language)
- `discounts` 1—N `discount_translations` (one per language)
- `orders` 1—N `order_items`
- `order_items` 1—N `order_item_options` (optional)
- `orders` 1—N `payments` (support split payments later if needed)
- `orders` 1—1 (or 1—N) `fulfillment_tasks` (workflow detail TBD)
- `products` 1—1 `inventory_items` (basic) and 1—N `inventory_movements` (optional)
- `stores` 1—N `ui_label_translations` (multiple labels per language)

### 7) Tax Calculation Rules (Standard)
Tax calculation is simple and consistent. Rules:

1. **Tax rate source**: Read `stores.tax_rate` for the store associated with the order.
2. **Calculation**: 
   - If `tax_rate` is 0 or NULL → `tax_amount = 0` (no tax applied)
   - If `tax_rate` is set (e.g., 0.10 for 10%) → `tax_amount = (subtotal_amount - discount_amount) * tax_rate`
3. **Calculation basis**: Tax is calculated on **subtotal after discounts** (applied at item or order level).
4. **Rounding**: Tax amounts should be rounded to currency precision (typically 2 decimal places). Rounding method TBD (half-up, half-even, etc.).
5. **Storage**: Calculated tax amounts are stored on:
   - `order_items.line_tax` (per-item tax, calculated proportionally)
   - `orders.tax_amount` (order total tax = sum of line taxes)
6. **Simplicity**: One tax rate per store, applied uniformly to all orders. No complex rules or exemptions.

### 8) Order Lifecycle (Standard)
Define a consistent set of statuses used across portals:
- **New**: order created, not yet started
- **Preparing**: inventory/process started (at least one item is being prepared)
- **Pending for Bill**: all items are ready for pickup, waiting for payment
- **Paid**: payment has been processed, order is paid
- **Completed**: picked up / fulfilled
- **Cancelled**: cancelled before completion

**Item-Level Status Tracking**:
Each order item has its own preparation status:
- **pending**: item not yet started
- **start_making**: item preparation has started
- **item_done**: item preparation is complete
- **ready_for_pickup**: item is ready for customer pickup

**Order Status Auto-Update Rules**:
- Order status automatically transitions to **"Pending for Bill"** when ALL items in the order reach `ready_for_pickup` status
- Order status transitions to **"Paid"** when payment is recorded (via payment API)
- Order status can be manually updated by Admin/Inventory staff if needed

**Order Modification Rules**:
- Orders can be modified (add/remove items) when status is: **New**, **Preparing**, or **Pending for Bill**
- Orders CANNOT be modified when status is: **Paid**, **Completed**, or **Cancelled**
- When items are added to an order in **"Pending for Bill"** status, the order status automatically changes back to **"Preparing"** (since new items need to be prepared)

Rules (high-level):
- Only authorized roles can transition states.
- State transitions must be validated server-side.
- Record timestamps for key transitions (created/started/ready/completed/cancelled).
- Item-level status changes trigger order status auto-updates when appropriate.

### 8.2) Store Hours Validation (Standard)
Store hours define when the store is open for business. System should validate order placement based on operating hours.

#### Store Hours Configuration:
- **Per-day hours**: Configure open/close times for each day of week (Monday-Sunday).
- **Closed days**: Mark specific days as closed (e.g., `is_closed = true`).
- **Quick override**: `is_open` flag on stores table allows immediate store closure (emergency or manual override).

#### Validation Rules:
1. **Order Placement Validation**:
   - Before creating an order, check if store is currently open:
     - Check `stores.is_open` flag (if false, reject order).
     - Check current day's `store_hours` (if closed or outside hours, reject order).
   - **Override Capability**: Admin and Cashier roles can override store hours validation by including `ignore_store_hours=true` parameter in order creation request (`POST /api/v1/orders`).
   - Validation is configurable (can be disabled for testing or special circumstances).
   - When override is used, order is created successfully even if store appears closed (for special circumstances, emergency orders, etc.).

2. **Time Zone Handling**:
   - Store hours are stored in store's local timezone (`stores.timezone`).
   - Validation uses store's local time, not server UTC time.

3. **API Endpoints**:
   - `GET /api/v1/stores/{store_id}/is-open` - Check current open status (public endpoint for customer portal).
   - Customer portal should check this before allowing order placement.

4. **Business Rules**:
   - Orders placed during closed hours should be rejected with clear error message.
   - Exception: Admin/Cashier may have override (for special circumstances).
   - Store hours can be updated at any time (changes apply immediately).

### 8.1) Multi-Language Support (Standard)
Multi-language support allows stores to serve customers in different languages. All customer-facing content (products, categories, UI labels) can be translated.

#### Supported Languages:
- **English (en)**: Default language, required for all stores
- **French (fr)**: Optional
- **Chinese (zh)**: Optional

#### Language Configuration:
- **Store-level**: Each store configures `default_language` and `supported_languages`
- **Default**: If translation not available for selected language, fall back to default language (English)
- **Language codes**: Use ISO 639-1 codes ('en', 'fr', 'zh')

#### Translation Storage:
- **Translation tables**: Separate translation tables for each translatable entity:
  - `category_translations` (for category names)
  - `product_translations` (for product names and descriptions)
  - `product_option_translations` (for option group names)
  - `product_option_value_translations` (for option value names)
  - `discount_translations` (for discount names)
  - `ui_label_translations` (for frontend UI labels, buttons, messages, form labels, error messages, etc.)
- **Base language**: Original content stored in main tables (`categories.name`, `products.name`, etc.) as default/fallback
- **Translation structure**: Each translation record links to parent entity + language code
- **UI Label Keys**: Use dot notation for label keys (e.g., `button.add_to_cart`, `label.total`, `message.order_placed`, `error.invalid_email`, `form.label.email`)

#### Translation Management:
- **Admin creates translations**: Admin portal allows creating/updating translations for each language
- **Required fields**: At minimum, product/category names should be translated
- **Optional fields**: Descriptions can be translated (fallback to default if missing)

#### API Behavior:
- **Language parameter**: All catalog/list endpoints accept `?language=en|fr|zh` query parameter
- **Default behavior**: If no language specified, use store's `default_language`
- **Fallback logic**: If translation missing for requested language, return default language content
- **Response format**: API returns translated content based on language parameter

#### Frontend Integration:
- **Language switching**: All portals (Customer, Cashier, Inventory) support language switcher
- **Language persistence**: Selected language stored in browser (localStorage/sessionStorage)
- **API calls**: Frontend includes `language` parameter in all API requests
- **UI labels**: Frontend retrieves UI labels from backend API on page load or language change
  - Frontend calls `GET /api/v1/stores/{store_id}/ui-labels?language={lang}` to get all labels for selected language
  - Labels are cached in frontend (in-memory or localStorage) for performance
  - When language changes, frontend re-fetches labels for new language
  - Frontend uses label keys (e.g., `button.add_to_cart`) to look up translated text
  - If label missing for selected language, fallback to default language (English)

#### Business Rules:
- English (en) is always required (default language)
- If translation missing, always fall back to English
- Admin must configure translations before customers can use that language
- Language selection applies to entire session/portal
- Receipts can be generated in selected language (if translations available) by including `language` parameter in receipt API requests

#### API Endpoints (to be added):
- `GET /api/v1/stores/{store_id}/languages` - Get supported languages
- `GET /api/v1/products?language={lang}` - Get products in specified language
- `GET /api/v1/categories?language={lang}` - Get categories in specified language
- `POST /api/v1/products/{product_id}/translations` - Create/update product translation (Admin)
- `POST /api/v1/categories/{category_id}/translations` - Create/update category translation (Admin)
- Similar endpoints for options, option values, discounts
- `GET /api/v1/stores/{store_id}/ui-labels?language={lang}` - Get all UI labels for store in specified language (Public/Admin)
- `GET /api/v1/stores/{store_id}/ui-labels/{label_key}?language={lang}` - Get specific UI label (Public/Admin)
- `POST /api/v1/stores/{store_id}/ui-labels` - Create/update UI label translation (Admin)
- `DELETE /api/v1/stores/{store_id}/ui-labels/{label_key}/{language_code}` - Delete UI label translation (Admin)

### 8.2) Receipt Generation (Standard)
Receipt generation is a Standard feature required for all orders. Receipts must be generated in multiple formats to support different use cases.

#### Receipt Requirements:
1. **Content**: Receipts must include:
   - Store name and contact information (name, address, phone, email from `stores` table)
   - Order number and date/time
   - Order items with quantities, prices, and modifiers/options
   - Subtotal, discounts (if any), tax amount, and total
   - Payment information (method, amount, status)
   - Customer information (if provided: name, email, phone)
   - Table number (if dine-in order)

2. **Formats**:
   - **HTML**: For display in web browsers (customer portal, cashier portal)
   - **PDF (Standard)**: For printing on standard 8.5" x 11" paper (for regular printers)
   - **PDF (Receipt Printer)**: For printing on thermal receipt printers (2", 3", or 4" width)
   - **Raw Text/ESC-POS**: Optional format for direct thermal printer communication (future consideration)

3. **Access**: Receipts should be accessible by:
   - Customers (for their own orders)
   - Cashiers (for processing payments)
   - Admins (for all orders)

4. **Implementation**:
   - Use template engine (Jinja2) for HTML receipts
   - Use PDF library (weasyprint or reportlab) for PDF generation
   - Receipts should be generated on-demand (not pre-generated and stored)
   - Support basic styling/branding (store logo, colors)
   - Support multi-language receipts via optional `language` parameter
   - **Receipt Printer Support**: 
     - Support different receipt widths: 2" (58mm), 3" (80mm), or 4" (112mm)
     - Receipt printer format should be optimized for narrow width (condensed layout, smaller fonts, minimal margins)
     - Store can configure receipt printer width in store settings (default: 3" / 80mm)
     - Receipt printer PDF should use appropriate page size (e.g., 80mm x variable length for 3" width)
     - Content should be formatted to fit within receipt width (text wrapping, truncated long product names if needed)

5. **API Endpoints**:
   - `GET /api/v1/orders/{order_id}/receipt?language={lang}` - Returns HTML receipt (optional `language` parameter: en, fr, zh)
   - `GET /api/v1/orders/{order_id}/receipt.pdf?language={lang}&format=standard` - Returns standard PDF receipt (8.5" x 11" format, optional `language` parameter: en, fr, zh)
   - `GET /api/v1/orders/{order_id}/receipt.pdf?language={lang}&format=thermal` - Returns thermal receipt printer PDF (narrow width, optional `language` parameter: en, fr, zh)
   - If `language` parameter is provided, receipt content (product names, labels, messages) is generated in that language (if translations available, otherwise falls back to default language).
   - If `language` parameter is omitted, receipt is generated in store's default language.
   - If `format=thermal` is specified, receipt width is determined by store's receipt printer width setting (from `stores.receipt_printer_width` field).
   - Default format: `format=standard` (if not specified, returns standard PDF).

6. **Future Enhancements (Pro)**:
   - Customizable receipt templates
   - Email/SMS receipt delivery
   - Receipt reprinting with audit trail

### 9) API Requirements (High Level)
Backend should expose versioned REST APIs (or equivalent) to support portals. All APIs follow standardized response formats and pagination (see details below).

#### 9.1) API Response Format Standardization
All API endpoints must follow a consistent response format for both success and error cases. See `requirement.api.summary.md` for detailed response format specifications.

**Key Requirements:**
- **Success responses**: Include `data` field with resource(s), optional `message` field
- **List responses**: Include `pagination` metadata with page, limit, total, etc.
- **Error responses**: Include `error` object with `code`, `message`, and optional `details`
- **HTTP status codes**: Use standard HTTP status codes (200, 201, 204, 400, 401, 403, 404, 409, 422, 429, 500)
- **Validation errors**: Return field-level error details in `error.details` object

#### 9.2) Pagination Requirements
All list endpoints (GET endpoints returning arrays) must support pagination.

**Pagination Parameters:**
- `page` (integer, default: 1): Page number (1-based)
- `limit` (integer, default: 20, max: 100): Items per page
- `offset` (integer, optional): Alternative to page (0-based)

**Pagination Strategy:**
- Use **offset-based pagination** (simple and sufficient for Standard version)
- Calculate offset: `offset = (page - 1) * limit`
- Return pagination metadata in response: `page`, `limit`, `total`, `total_pages`, `has_next`, `has_prev`

**Default Values:**
- Default page size: 20 items
- Maximum page size: 100 items (requests exceeding this are capped)
- Minimum page size: 1 item

**Sorting:**
- Support `sort` parameter: `sort=field_name` (ascending) or `sort=-field_name` (descending)
- Support multiple fields: `sort=field1,-field2`
- Default sort: Usually by `created_at` descending or `id` descending

See `requirement.api.summary.md` for detailed pagination format specifications.

#### 9.3) File Serving
Backend must serve uploaded files (product images, branding assets) via a dedicated file serving endpoint.

**File Serving Endpoint:**
- `GET /api/v1/files/{type}/{filename}` - Serve uploaded files
- **Types**: `products`, `branding/icon`, `branding/logo`, `branding/background`
- **Access**: Public (files are publicly accessible via URL)
- **Response**: Binary file content with appropriate Content-Type header

**File URL Format:**
- Files stored in: `uploads/{type}/` directory structure
- URLs: `/api/v1/files/products/{filename}` or `/api/v1/files/branding/logo/{filename}`
- Database stores relative path or full URL (configurable)

#### 9.4) API Endpoint Coverage
Backend must expose versioned REST APIs to support portals. Endpoint shape is TBD, but must cover:
- **Auth**: login/logout, current user, roles
- **Catalog**: list/get products/categories, manage products (Admin), upload product images
- **Multi-language**: serve translations for products/categories/modifiers based on language parameter, manage translations (Admin)
- **Store Hours**: configure operating hours, validate order placement during hours
- **Tax Management**: update store tax rate (Admin; part of store settings)
- **Branding Management**: upload store icon, logo, background picture, configure theme (colors, fonts) (Admin)
- **Discounts**: list/create/update/disable discounts (Admin)
- **Table QR resolution (Customer)**:
  - resolve scanned `code` → store/table context (and return minimal store info / menu scope)
  - optional: create a short-lived “ordering session” token tied to `(store, table)`
- **Self-order entry (Customer)**:
  - resolve/validate a table by **table number** (store-scoped; table must exist in `dining_tables`)
  - start/validate an email-based ordering context for takeaway (`customer_email`)
  - start walk-in/counter ordering context (no table, no email required; just store context)
- **Orders**:
  - create order (Customer/Cashier) - order is created with all items in a single request (no separate cart persistence)
  - Customer portal maintains cart in frontend (browser session/memory) and submits entire cart as order
  - Cashier portal can add items incrementally or create order with all items at once
  - get order status/details
  - update order status (Admin/Inventory)
  - update order items (add/remove items) - only allowed when order status is New, Preparing, or Pending for Bill
  - update item-level status (Inventory: start_making, item_done, ready_for_pickup)
- **Fulfillment**: prep queue, assign tasks, mark ready/completed
- **Receipts**: generate receipts for orders (HTML for display, PDF for printing) with optional language parameter for multi-language support
- **Refunds/Voids**: process refunds (full/partial) and void payments with reason tracking
- **Reports**: order summaries and basic exports (detail TBD)

### 10) Non-Functional Requirements
- **Security**: password hashing (if local), least-privilege RBAC, input validation.
- **Performance**: handle common "cashier" peak usage with fast product search and order submission.
- **Reliability**: idempotent operations where needed (e.g., submit order).
- **Observability**: structured logging; error tracking; basic metrics (detail TBD).
- **Data integrity**: transactional updates for order creation and inventory reservation.

### 10.1) Testing Requirements (Mandatory)
Testing is critical to ensure code quality and reliability. All backend code must be thoroughly tested.

#### Test Coverage Requirements
- **API Tests**: **100% coverage** required for all API endpoints.
  - Every endpoint must have tests covering:
    - Success cases (happy paths)
    - Error cases (validation errors, not found, unauthorized, etc.)
    - Edge cases (boundary conditions, empty inputs, etc.)
    - Authentication/authorization scenarios
- **Unit Tests**: **Greater than 95% code coverage** required for all business logic.
  - All functions, methods, and classes must be unit tested.
  - Critical business logic (order calculation, tax calculation, discount application) must have 100% coverage.
  - Test coverage must be measured and reported during build.

#### Test Project Structure
- **Separate test project**: All tests must be in a **separate project/folder** from the main backend code.
  - Suggested structure: `src/backend/tests/` or `src/backend.test/` (tooling-dependent)
  - Test project should mirror the structure of the main backend project for organization.
  - Test project must be clearly separated and not mixed with production code.

#### Test Types Required
1. **Unit Tests**:
   - Test individual functions, methods, and classes in isolation.
   - Mock external dependencies (database, external APIs, file system).
   - Fast execution, no external dependencies.
2. **Integration Tests**:
   - Test interactions between components (e.g., API + database).
   - Test database operations with test database (MySQL/MSSQL).
   - Test API endpoints with real request/response cycles.
3. **API Tests** (End-to-End):
   - Test complete API workflows (e.g., create order → add items → submit → payment).
   - Test authentication/authorization flows.
   - Test error handling and edge cases.

#### Coverage Reporting
- **Build-time coverage reporting**: Coverage reports must be generated and visible during build process.
  - Coverage reports should show:
    - Overall coverage percentage
    - Coverage by module/package
    - Coverage by file
    - Line-by-line coverage (optional but recommended)
  - Coverage reports should be generated in multiple formats:
    - Console output (for immediate feedback)
    - HTML report (for detailed review)
    - XML/JSON report (for CI/CD integration)
- **Coverage thresholds**: Build should fail if coverage falls below required thresholds:
  - API tests: 100% (hard requirement)
  - Unit tests: 95% (hard requirement)
- **Coverage tools**: Use industry-standard Python coverage tools (e.g., `coverage.py`, `pytest-cov`).

#### Test Execution
- **Local development**: Developers must be able to run all tests locally.
  - Command to run all tests: `pytest` or equivalent
  - Command to run with coverage: `pytest --cov` or equivalent
  - Command to generate coverage report: `coverage report` and `coverage html`
- **CI/CD integration**: Tests must run automatically in CI/CD pipeline.
  - All tests must pass before code can be merged.
  - Coverage reports must be generated and published in CI/CD.
  - Build must fail if coverage thresholds are not met.

#### Test Data Management
- **Test databases**: Use separate test databases (MySQL/MSSQL) for integration tests.
  - Test databases should be created/destroyed or reset before/after test runs.
  - Use database migrations in test setup.
  - Ensure tests are isolated (no shared state between tests).
- **Test fixtures**: Use fixtures/factories for creating test data.
  - Avoid hardcoding test data in individual tests.
  - Use reusable test data builders/factories.

#### Testing Tools & Frameworks (Python)
- **Test framework**: Use `pytest` (recommended) or `unittest`.
- **Coverage tool**: Use `coverage.py` with `pytest-cov` plugin.
- **API testing**: Use `pytest` with `httpx` or `requests` for API endpoint testing.
- **Database testing**: Use test database instances or in-memory databases where applicable.
- **Mocking**: Use `unittest.mock` or `pytest-mock` for mocking dependencies.

#### Test Quality Standards
- **Test naming**: Tests must have descriptive names that explain what they test.
  - Example: `test_create_order_with_valid_items_succeeds()`
  - Example: `test_create_order_with_invalid_product_id_returns_404()`
- **Test organization**: Tests should be organized by feature/module.
  - Mirror the structure of the main codebase.
  - Group related tests in test classes or modules.
- **Test independence**: Each test must be independent and not rely on other tests.
  - Tests should be able to run in any order.
  - Tests should clean up after themselves (or use fixtures that do).

#### Documentation Requirements
- **Test documentation**: Test code should be well-documented.
  - Complex test scenarios should have comments explaining the test case.
  - Test fixtures should be documented.
- **Coverage reports**: Coverage reports should be accessible and reviewable.
  - HTML reports should be generated and stored (e.g., in CI/CD artifacts).
  - Coverage trends should be tracked over time (optional but recommended).

### 11) Compatibility Notes (MySQL + MSSQL)
- Use portable data types (e.g., avoid engine-specific JSON features unless abstracted).
- Be explicit about timezone handling (store timezone vs UTC storage; approach TBD).
- Avoid relying on case-sensitive collations unless explicitly configured.
- Migrations must be tested on both engines.

### 12) Open Questions (To finalize in detailed design)
- Exact role set and permissions per portal.
- Discount rules (stacking, exclusions, product/category scope).
- Tax rounding method (half-up, half-even, etc.) and precision handling.
- Inventory behavior for Standard (reserve on order vs reduce on completion).
- Customer identity: anonymous, name/phone only, or accounts (membership is Pro).
- Receipt template design and customization options (basic templates included in Standard).
- Product image storage location (local filesystem vs cloud storage like S3).
- Store hours enforcement strictness (hard block vs warning for cashiers).
- Partial refund implementation details (separate refund records vs single payment with refund_amount field).
- Order number generation implementation details (timezone handling for timestamp, collision handling if same timestamp + random occurs).


