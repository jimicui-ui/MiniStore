## MiniStore — Admin Portal Requirements (Standard)

### 1) Purpose
This document defines the detailed requirements for the **Admin Portal** of MiniStore Standard (Phase 1). The Admin Portal is the primary interface for store owners and administrators to configure and manage all aspects of their store operations, including products, orders, users, settings, and reporting.

### 2) Scope
The Admin Portal provides comprehensive management capabilities for:
- Store configuration and settings
- Product catalog management
- Order oversight and management
- User and role management
- Table management for dine-in ordering
- Discount management
- Inventory tracking
- Payment processing (refunds, voids)
- Reporting and analytics
- Receipt generation

### 3) Authentication & Access Control

#### 3.1 Authentication
- **Login**: Admin users authenticate using email/username and password
- **Session Management**: JWT token-based authentication with refresh tokens
- **Logout**: Secure logout that invalidates session/token
- **Password Security**: Passwords must be hashed (bcrypt) and meet complexity requirements

#### 3.2 Role-Based Access
- **Admin Role**: Full access to all Admin Portal features
- **Minimum Required Roles**: Admin, Cashier, Inventory Staff (as defined in main requirements)
- **Permission Model**: Role-based permissions control access to specific features (exact permissions TBD during implementation)

#### 3.3 API Endpoints
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/me` - Get current user info
- `GET /api/v1/auth/roles` - Get current user's roles and permissions

---

## 4) Store Management

### 4.1 Store Settings
Admin can configure core store settings that affect all operations.

#### 4.1.1 Basic Store Information
- **Store Name**: Display name of the store
- **Timezone**: Store's local timezone (for accurate time handling)
- **Currency**: Store's currency (e.g., USD, EUR)
- **Tax Rate**: Simple percentage tax rate (0.00 = no tax, e.g., 0.10 = 10%)
  - Applied uniformly to all orders
  - Calculated on subtotal after discounts
- **Contact Information**:
  - **Address**: Store physical address (optional; displayed on receipts)
  - **Phone**: Store phone number (optional; displayed on receipts)
  - **Email**: Store email address (optional; displayed on receipts)
- **Language Configuration**: 
  - **Default Language**: Set default language (English, French, or Chinese). Default: English.
  - **Supported Languages**: Configure which languages the store supports (can enable/disable French and Chinese)
  - **Language Codes**: English='en', French='fr', Chinese='zh'
- **Receipt Printer Width**: Configure receipt printer width for text receipts
  - Options: 2" (58mm = 48 chars), 3" (80mm = 64 chars - default), or 4" (112mm = 80 chars)
  - Determines the character width of plain text receipt format
  - Default: 3" (80mm = 64 characters)

#### 4.1.2 Store Status
- **Quick Open/Close Toggle**: `is_open` flag for immediate store closure (emergency or manual override)
- **Store Hours Configuration**: Configure operating hours for each day of week
  - Set open/close times for Monday through Sunday
  - Mark specific days as closed
  - System validates order placement during operating hours (configurable enforcement)

#### 4.1.3 Branding
Admin can customize the visual appearance of customer-facing portals (Customer Order Portal, Cashier Portal) to match store branding.

**Branding Assets:**
- **Store Icon**: Upload store icon/favicon (small icon displayed in browser tab, typically 32x32 or 16x16 pixels)
  - Formats: ICO, PNG
  - Used for: Browser favicon, app icons
- **Store Logo**: Upload store logo (main logo displayed on customer portal, receipts)
  - Formats: PNG, JPEG, SVG (recommended)
  - Used for: Customer portal header, receipts, branding
- **Background Picture**: Upload background image for customer portal display
  - Formats: JPEG, PNG, WebP
  - Used for: Customer portal background, visual branding
  - Recommended size: 1920x1080 or similar (will be optimized/resized by system)

**Theme Customization:**
- **Primary Color**: Set primary brand color (used for buttons, highlights, accents)
- **Secondary Color**: Set secondary brand color (used for complementary elements)
- **Text Color**: Set text color for readability
- **Font Family**: Select font family (from predefined list or custom)
- **Font Size**: Adjust base font size (small, medium, large)

**Branding Storage:**
- All branding assets (icon, logo, background) are uploaded and stored via backend
- Images are stored locally or in cloud storage (S3, etc.)
- System returns URLs for stored assets
- Assets can be updated/replaced at any time

**Branding Application:**
- Branding applies to:
  - Customer Order Portal (background, logo, colors, fonts)
  - Receipts (logo, colors)
  - Cashier Portal (optional - can use same branding)
- Changes take effect immediately after saving

#### 4.1.4 API Endpoints
- `GET /api/v1/stores/{store_id}` - Get store details (including contact information)
- `PUT /api/v1/stores/{store_id}` - Update store settings (including contact information: address, phone, email)
- `GET /api/v1/stores/{store_id}/settings` - Get store settings (including branding, contact info)
- `GET /api/v1/stores/{store_id}/hours` - Get operating hours
- `PUT /api/v1/stores/{store_id}/hours` - Update operating hours
- `GET /api/v1/stores/{store_id}/is-open` - Check if store is currently open
- `GET /api/v1/stores/{store_id}/languages` - Get supported languages
- `PUT /api/v1/stores/{store_id}/languages` - Update language configuration
- `POST /api/v1/stores/{store_id}/branding/icon` - Upload store icon
- `POST /api/v1/stores/{store_id}/branding/logo` - Upload store logo
- `POST /api/v1/stores/{store_id}/branding/background` - Upload background picture
- `DELETE /api/v1/stores/{store_id}/branding/icon` - Delete store icon
- `DELETE /api/v1/stores/{store_id}/branding/logo` - Delete store logo
- `DELETE /api/v1/stores/{store_id}/branding/background` - Delete background picture
- `PUT /api/v1/stores/{store_id}/branding/theme` - Update theme settings (colors, fonts)

#### 4.1.5 Language Configuration
Admin can configure which languages the store supports for customer-facing content.

- **Default Language**: Set default language (English, French, or Chinese). Default: English.
- **Supported Languages**: Enable/disable French and Chinese support
- **Language Codes**: English='en', French='fr', Chinese='zh'
- **Language Selection**: Once enabled, admin can create translations for products, categories, modifiers, discounts
- **Customer Experience**: Customers can switch languages in customer portal; content displays in selected language

#### 4.1.6 Business Rules
- Store hours are stored in store's local timezone
- Validation uses store's local time, not server UTC time
- Orders placed during closed hours should be rejected (unless Admin/Cashier override)
- **Store Hours Override**: Admin and Cashier can override store hours validation by including `ignore_store_hours=true` parameter when creating orders via `POST /api/v1/orders` API
- Store hours can be updated at any time (changes apply immediately)
- `is_open` flag provides quick override for emergency closure
- English (en) is always required as default language
- If translation missing for selected language, system falls back to English

---

## 5) Product Management

### 5.1 Categories
Admin can organize products into categories for better menu organization.

#### 5.1.1 Category Operations
- **Create Category**: Add new product category with name and sort order (in default language)
- **Update Category**: Modify category name, sort order, active status
- **Delete/Disable Category**: Soft delete or disable category (products can remain but category hidden)
- **List Categories**: View all categories with filters (active/inactive)
- **Category Translations**: Manage translations for category names in supported languages (English, French, Chinese)

#### 5.1.2 Category Fields
- `id`, `store_id`, `name`, `sort_order`, `is_active`

#### 5.1.3 API Endpoints
- `GET /api/v1/categories` - List categories
- `GET /api/v1/categories/{category_id}` - Get category details (with language parameter)
- `POST /api/v1/categories` - Create category
- `PUT /api/v1/categories/{category_id}` - Update category
- `DELETE /api/v1/categories/{category_id}` - Delete/disable category
- `GET /api/v1/categories/{category_id}/translations` - Get all translations for category
- `POST /api/v1/categories/{category_id}/translations` - Create/update category translation
- `DELETE /api/v1/categories/{category_id}/translations/{language_code}` - Delete category translation

### 5.2 Products
Admin manages the product catalog, which is the core of the ordering system.

#### 5.2.1 Product Operations
- **Create Product**: Add new product with name, description, price, category, SKU (optional)
- **Update Product**: Modify product details, pricing, availability
- **Delete/Disable Product**: Soft delete or disable product (prevents new orders, historical orders remain)
- **List Products**: View all products with filters (category, active, search)
- **Product Images**: Upload and manage product images (required for customer-facing products)

#### 5.2.2 Product Fields
- `id`, `store_id`, `category_id` (nullable), `sku` (optional), `name`, `description`, `base_price`, `is_active`, `image_url` (required), `created_at`, `updated_at`

#### 5.2.3 Product Images
- **Image Upload**: Upload product images via file upload
- **Supported Formats**: JPEG, PNG, WebP (recommended)
- **Size Limits**: Max 2MB (suggested), auto-resize to standard dimensions
- **Storage**: Images stored locally or in cloud storage (S3, etc.)
- **Image URL**: System returns URL to store in `image_url` field
- **Image Management**: Delete/replace product images

#### 5.2.4 Product Availability
- Products with `is_active = false` are hidden from customer portal
- Products can be linked to inventory for stock tracking
- Out-of-stock handling: Products with `on_hand_qty = 0` should be marked unavailable or hidden (workflow TBD)

#### 5.2.5 Product Translations (Multi-Language)
Admin can manage translations for products in supported languages (English, French, Chinese).

- **Create Translation**: Add translation for product name and description in each supported language
- **Update Translation**: Modify existing translations
- **Delete Translation**: Remove translation (falls back to default language)
- **Translation Fields**: 
  - Product name (required)
  - Product description (optional, falls back to default if missing)
- **Default Language**: English is always the base/default language
- **Fallback Logic**: If translation missing for selected language, system displays default language (English)

#### 5.2.6 Translation Management Workflow
- Admin creates product in default language (English)
- Admin can then add translations for French and/or Chinese
- Translations are stored separately in `product_translations` table
- Frontend requests products with `?language=fr` parameter to get French translations
- If French translation missing, API returns English (default) content

#### 5.2.7 API Endpoints
- `GET /api/v1/products` - List products (with filters: store, category, active, search)
- `GET /api/v1/products/{product_id}` - Get product details (with options/modifiers, image)
- `POST /api/v1/products` - Create product
- `PUT /api/v1/products/{product_id}` - Update product
- `DELETE /api/v1/products/{product_id}` - Delete/disable product
- `POST /api/v1/products/{product_id}/image` - Upload product image
- `DELETE /api/v1/products/{product_id}/image` - Delete product image
- `GET /api/v1/products/{product_id}/translations` - Get all translations for product
- `POST /api/v1/products/{product_id}/translations` - Create/update product translation
- `DELETE /api/v1/products/{product_id}/translations/{language_code}` - Delete product translation

### 5.3 Product Options / Modifiers
Admin can configure product customization options (e.g., size, milk type) for restaurant/coffee shop use cases.

#### 5.3.1 Option Groups
- **Create Option Group**: Define modifier groups (e.g., "Size", "Milk Type")
- **Option Group Fields**: `name`, `selection_type` (single/multi), `is_required`, `min_select`, `max_select`, `sort_order`
- **Update/Delete**: Modify or remove option groups

#### 5.3.2 Option Values
- **Add Option Values**: Define choices within an option group (e.g., "Large", "Oat Milk")
- **Option Value Fields**: `name`, `price_delta` (additional cost), `is_active`, `sort_order`
- **Update/Delete**: Modify or remove option values

#### 5.3.3 Business Rules
- Options are linked to specific products
- Price deltas are added to base product price when selected
- Required options must be selected when ordering
- Multi-select options allow multiple choices (within min/max limits)

#### 5.3.4 Option Translations (Multi-Language)
Admin can manage translations for product options and option values.

- **Option Group Translations**: Translate option group names (e.g., "Size" → "Taille" in French)
- **Option Value Translations**: Translate option value names (e.g., "Large" → "Grand" in French)
- **Translation Management**: Create/update/delete translations for each supported language
- **Fallback**: If translation missing, displays default language (English)

#### 5.3.5 API Endpoints
- `GET /api/v1/products/{product_id}/options` - Get product options/modifiers
- `POST /api/v1/products/{product_id}/options` - Create product option group
- `PUT /api/v1/product-options/{option_id}` - Update product option group
- `DELETE /api/v1/product-options/{option_id}` - Delete product option group
- `POST /api/v1/product-options/{option_id}/values` - Add option value
- `PUT /api/v1/product-option-values/{value_id}` - Update option value
- `DELETE /api/v1/product-option-values/{value_id}` - Delete option value
- `GET /api/v1/product-options/{option_id}/translations` - Get all translations for option
- `POST /api/v1/product-options/{option_id}/translations` - Create/update option translation
- `GET /api/v1/product-option-values/{value_id}/translations` - Get all translations for option value
- `POST /api/v1/product-option-values/{value_id}/translations` - Create/update option value translation

---

## 6) Discount Management

### 6.1 Discount Configuration
Admin can create and manage discounts to promote sales.

#### 6.1.1 Discount Types
- **Percentage Discount**: Apply percentage off (e.g., 10% off)
- **Fixed Amount Discount**: Apply fixed amount off (e.g., $5 off)

#### 6.1.2 Discount Fields
- `id`, `store_id`, `name`, `type` (percent/fixed), `value`, `is_active`, `start_at` (nullable), `end_at` (nullable)

#### 6.1.3 Discount Targets (Optional)
- **Product-Specific**: Apply discount to specific products
- **Category-Specific**: Apply discount to product categories
- **Order-Wide**: Apply discount to entire order

#### 6.1.4 Discount Rules
- Discounts can have start/end dates (time-limited promotions)
- Active discounts are automatically applied during order creation
- **Discount Expiration Handling**: Discount validity is checked at **order creation time**. If a discount expires or becomes inactive between when items are added to the cart and when the order is submitted, the discount will be rejected and order creation will fail. Once an order is created with a discount, the discount amount is locked and will not change even if the discount expires later.
- Discount rules (stacking, exclusions) TBD during implementation

#### 6.1.5 Discount Translations (Multi-Language)
Admin can manage translations for discount names.

- **Discount Name Translations**: Translate discount names in supported languages
- **Translation Management**: Create/update/delete translations for each supported language
- **Fallback**: If translation missing, displays default language (English)

#### 6.1.6 API Endpoints
- `GET /api/v1/discounts` - List discounts (with filters: store, active, date range)
- `GET /api/v1/discounts/{discount_id}` - Get discount details
- `POST /api/v1/discounts` - Create discount
- `PUT /api/v1/discounts/{discount_id}` - Update discount
- `DELETE /api/v1/discounts/{discount_id}` - Delete/disable discount
- `POST /api/v1/discounts/{discount_id}/apply` - Apply discount to order (if applicable)
- `GET /api/v1/discounts/{discount_id}/translations` - Get all translations for discount
- `POST /api/v1/discounts/{discount_id}/translations` - Create/update discount translation

---

## 6.2 UI Label Management (Multi-Language)
Admin can manage translations for all UI labels, buttons, messages, and static text displayed in the frontend portals.

#### 6.2.1 UI Label Types
UI labels include:
- **Buttons**: "Add to Cart", "Checkout", "Submit Order", "Cancel", "Save", "Delete", etc.
- **Labels**: "Total", "Subtotal", "Tax", "Quantity", "Price", "Order Status", etc.
- **Messages**: "Order placed successfully", "Payment received", "Order ready for pickup", etc.
- **Form Labels**: "Email", "Name", "Phone", "Table Number", "Special Instructions", etc.
- **Error Messages**: "Invalid email", "Order not found", "Payment failed", etc.
- **Status Labels**: "Pending", "Preparing", "Pending for Bill", "Paid", "Completed", "Cancelled", etc.

#### 6.2.2 Label Key Convention
Labels use dot notation for organization:
- `button.*` - All button labels (e.g., `button.add_to_cart`, `button.checkout`)
- `label.*` - General labels (e.g., `label.total`, `label.quantity`)
- `message.*` - Success/info messages (e.g., `message.order_placed`, `message.payment_received`)
- `error.*` - Error messages (e.g., `error.invalid_email`, `error.order_not_found`)
- `form.*` - Form labels (e.g., `form.label.email`, `form.label.name`)
- `status.*` - Status labels (e.g., `status.pending`, `status.ready`)

#### 6.2.3 Translation Management
- **Create Translation**: Add translation for UI label in each supported language
- **Update Translation**: Modify existing label translations
- **Delete Translation**: Remove translation (falls back to default language)
- **Bulk Import**: Admin can import/export label translations (CSV/JSON format) for easier management
- **Default Labels**: System provides default English labels for common UI elements
- **Custom Labels**: Admin can add custom labels for store-specific text

#### 6.2.4 Translation Workflow
- Admin creates/updates UI label translations in Admin Portal
- Translations stored in `ui_label_translations` table
- Frontend portals fetch all labels on page load: `GET /api/v1/stores/{store_id}/ui-labels?language={lang}`
- Frontend caches labels in memory/localStorage for performance
- When user switches language, frontend re-fetches labels for new language
- If translation missing, frontend displays default language (English) text

#### 6.2.5 API Endpoints
- `GET /api/v1/stores/{store_id}/ui-labels` - Get all UI labels for store (with language parameter)
- `GET /api/v1/stores/{store_id}/ui-labels/{label_key}` - Get specific UI label (with language parameter)
- `POST /api/v1/stores/{store_id}/ui-labels` - Create/update UI label translation
- `DELETE /api/v1/stores/{store_id}/ui-labels/{label_key}/{language_code}` - Delete UI label translation

#### 6.2.6 Example Labels
Common UI labels that should be translated:
- `button.add_to_cart` → "Add to Cart" (en), "Ajouter au panier" (fr), "加入购物车" (zh)
- `label.total` → "Total" (en), "Total" (fr), "总计" (zh)
- `message.order_placed` → "Order placed successfully" (en), "Commande passée avec succès" (fr), "订单已成功下单" (zh)
- `error.invalid_email` → "Invalid email address" (en), "Adresse e-mail invalide" (fr), "无效的电子邮件地址" (zh)
- `form.label.email` → "Email" (en), "E-mail" (fr), "电子邮件" (zh)
- `status.pending_for_bill` → "Pending for Bill" (en), "En attente de facture" (fr), "等待账单" (zh)
- `status.paid` → "Paid" (en), "Payé" (fr), "已付款" (zh)

---

## 7) Order Management

### 7.1 Order Viewing
Admin can view and monitor all orders in the system.

#### 7.1.1 Order List
- **List All Orders**: View orders with filters:
  - Store (if multi-store)
  - Status (New, Preparing, Pending for Bill, Paid, Completed, Cancelled)
  - Date range
  - Customer (name, email, phone)
  - Order type (dine-in, takeaway, walk-in)
- **Order Details**: View complete order information:
  - Order number, date/time, status
  - Customer information (if provided)
  - Table number (if dine-in)
  - Order items with modifiers/options
  - Pricing breakdown (subtotal, discounts, tax, total)
  - Payment information
  - Order notes

#### 7.1.2 Order Status Management
- **Update Order Status**: Change order status (New → Preparing → Pending for Bill → Paid → Completed/Cancelled)
- **Status History**: View order status change history with timestamps
- **Status Transitions**: Only authorized roles can transition states (validated server-side)

#### 7.1.3 Order Modification
- **Update Order Notes**: Add or modify order notes
- **Update Customer Info**: Modify customer name, phone, email
- **Cancel Order**: Cancel orders (with reason tracking)
- **Order Modification Rules**: Orders can only be modified in certain statuses (rules TBD)

#### 7.1.4 API Endpoints
- `GET /api/v1/orders` - List orders (with filters: store, status, date range, customer)
- `GET /api/v1/orders/{order_id}` - Get order details
- `PUT /api/v1/orders/{order_id}` - Update order (notes, customer info)
- `PUT /api/v1/orders/{order_id}/status` - Update order status
- `GET /api/v1/orders/{order_id}/status` - Get order status history
- `DELETE /api/v1/orders/{order_id}` - Cancel order

### 7.2 Receipt Generation
Admin can generate and view receipts for any order.

#### 7.2.1 Receipt Formats
- **Plain Text Receipt (Primary)**: For printing on thermal receipt printers
  - Optimized for receipt printer widths: 58mm (48 chars), 80mm (64 chars), or 112mm (80 chars)
  - Formatted with proper alignment, separators, and line wrapping
  - Width configured in store settings (default: 3" / 80mm / 64 chars)
- **HTML Receipt (Secondary)**: For display in web browser
  - Wraps plain text receipt in HTML for web display
  - Preserves text formatting and alignment
- **Multi-Language Support**: Receipts can be generated in selected language (English, French, Chinese) by including `language` parameter in receipt API request

#### 7.2.2 Receipt Content
- Store name and contact information
- Order number and date/time
- Order items with quantities, prices, and modifiers/options
- Subtotal, discounts (if any), tax amount, and total
- Payment information (method, amount, status)
- Customer information (if provided: name, email, phone)
- Table number (if dine-in order)

#### 7.2.3 API Endpoints
- `GET /api/v1/orders/{order_id}/receipt?format=text&printer_width={width}&language={lang}` - Generate plain text receipt for receipt printer (default format)
  - `format`: `text` (default) or `html`
  - `printer_width`: Optional printer width in mm (58, 80, or 112). If not specified, uses store's `receipt_printer_width` setting
  - `language`: Optional language parameter (en, fr, zh)
- `GET /api/v1/orders/{order_id}/receipt?format=html&language={lang}` - Generate HTML receipt for web display
- **Receipt Printer Format**: Receipt width is determined by `printer_width` parameter or store's receipt printer width setting (58mm/80mm/112mm).

---

## 8) User & Role Management

### 8.1 User Management
Admin can manage all system users (staff members).

#### 8.1.1 User Operations
- **Create User**: Add new user with email/username, display name, password
- **Update User**: Modify user details (name, email, status)
- **Delete/Disable User**: Deactivate user account (soft delete)
- **List Users**: View all users with filters (store, role, status)

#### 8.1.2 User Fields
- `id`, `store_id`, `email` (or username), `display_name`, `password_hash`, `status` (active/disabled), `created_at`, `updated_at`

#### 8.1.3 Role Assignment
- **Assign Roles**: Assign one or more roles to users
- **View User Roles**: See which roles a user has
- **Update Roles**: Modify user's role assignments

#### 8.1.4 API Endpoints
- `GET /api/v1/users` - List all users (with filters: store, role, status)
- `GET /api/v1/users/{user_id}` - Get user details
- `POST /api/v1/users` - Create new user
- `PUT /api/v1/users/{user_id}` - Update user
- `DELETE /api/v1/users/{user_id}` - Delete/disable user
- `GET /api/v1/users/{user_id}/roles` - Get user's assigned roles
- `PUT /api/v1/users/{user_id}/roles` - Assign/update user roles

### 8.2 Role Management
Admin can manage roles and permissions (if custom roles are supported).

#### 8.2.1 Default Roles
- **Admin**: Full system access
- **Cashier**: Can create orders, process payments, handle refunds
- **Inventory Staff**: Can manage fulfillment/preparation workflow

#### 8.2.2 Role Operations
- **List Roles**: View all available roles
- **Create Role**: Create custom role (if supported)
- **Update Role**: Modify role details

#### 8.2.3 API Endpoints
- `GET /api/v1/roles` - List all roles
- `POST /api/v1/roles` - Create new role
- `PUT /api/v1/roles/{role_id}` - Update role

---

## 9) Table Management

### 9.1 Dining Tables
Admin manages dining tables for dine-in ordering functionality.

#### 9.1.1 Table Operations
- **Create Table**: Add new dining table with name/number, area, capacity
- **Update Table**: Modify table details (name, area, capacity, active status)
- **Delete/Disable Table**: Remove or deactivate table
- **List Tables**: View all tables for the store

#### 9.1.2 Table Fields
- `id`, `store_id`, `name_or_number`, `area` (nullable), `capacity` (nullable), `is_active`, `created_at`, `updated_at`

#### 9.1.3 Business Rules
- **Tables must be created before use**: Tables must exist in system before:
  - QR codes can be generated/linked to them
  - Customers can enter table numbers to place orders
  - Orders can reference them via `table_id`
- **Table QR Codes**: QR codes are generated/linked to tables (managed separately)

#### 9.1.4 API Endpoints
- `GET /api/v1/stores/{store_id}/tables` - List dining tables
- `GET /api/v1/tables/{table_id}` - Get table details
- `POST /api/v1/stores/{store_id}/tables` - Create dining table
- `PUT /api/v1/tables/{table_id}` - Update table
- `DELETE /api/v1/tables/{table_id}` - Delete/disable table

---

## 10) Inventory Management

### 10.1 Inventory Tracking
Admin can track product inventory levels (basic stock tracking).

#### 10.1.1 Inventory Operations
- **View Inventory**: List all inventory items with current stock levels
- **Update Inventory**: Modify `on_hand_qty`, `reorder_level`
- **Inventory Adjustments**: Record inventory movements (adjustments, sales, restocks)
- **View Movements**: View inventory movement history

#### 10.1.2 Inventory Fields
- `id`, `store_id`, `product_id`, `on_hand_qty`, `reserved_qty`, `reorder_level` (nullable)

#### 10.1.3 Inventory Movements
- **Movement Types**: adjustment, sale, restock
- **Movement Tracking**: Record quantity changes with reason and user
- **Audit Trail**: All inventory changes are logged

#### 10.1.4 Business Rules
- Inventory behavior (reserve on order vs reduce on completion) TBD during implementation
- Products can be linked to inventory for stock tracking
- Low stock alerts (if `on_hand_qty < reorder_level`) can be implemented

#### 10.1.5 API Endpoints
- `GET /api/v1/inventory/items` - List inventory items (with filters: store, product)
- `GET /api/v1/inventory/items/{item_id}` - Get inventory item details
- `PUT /api/v1/inventory/items/{item_id}` - Update inventory
- `POST /api/v1/inventory/items/{item_id}/adjust` - Record inventory adjustment
- `GET /api/v1/inventory/movements` - List inventory movements (with filters: product, date range)
- `GET /api/v1/products/{product_id}/inventory` - Get product inventory status

---

## 11) Payment Management

### 11.1 Payment Viewing
Admin can view payment information for all orders.

#### 11.1.1 Payment Operations
- **View Payments**: See payment history for orders
- **Payment Details**: View payment method, amount, status, timestamps

#### 11.1.2 Payment Fields
- `id`, `store_id`, `order_id`, `status` (unpaid/paid/voided/refunded-partial/refunded-full), `method` (cash/card/other), `amount`, `currency`, `paid_at`, `reference`, `refund_reason`, `refunded_by_user_id`, `refunded_at`

### 11.2 Refunds & Voids
Admin can process refunds and void payments.

#### 11.2.1 Refund Operations
- **Full Refund**: Refund entire payment amount
- **Partial Refund**: Refund portion of payment
- **Refund Reason**: Must provide reason for refund (required for audit)
- **Refund Tracking**: All refunds logged with user, timestamp, reason, amount

#### 11.2.2 Void Operations
- **Void Payment**: Cancel payment before completion
- **Void Reason**: Must provide reason for void (required for audit)

#### 11.2.3 Business Rules
- **Permissions**: Only Admin and Cashier roles can process refunds/voids
- **Refund Validation**: Can only refund paid payments
- **Multiple Partial Refunds**: Allowed (sum cannot exceed original payment amount)
- **Audit Trail**: All refunds/voids logged to `audit_logs`

#### 11.2.4 API Endpoints
- `GET /api/v1/orders/{order_id}/payments` - Get payment history for order
- `GET /api/v1/payments/{payment_id}` - Get payment details
- `PUT /api/v1/payments/{payment_id}` - Update payment (void, refund)
- `POST /api/v1/payments/{payment_id}/refund` - Process refund (full or partial, requires reason)
- `POST /api/v1/payments/{payment_id}/void` - Void payment (requires reason)

---

## 12) Reporting

### 12.1 Order Reports
Admin can generate reports to analyze store performance.

#### 12.1.1 Report Types
- **Order Summary**: Overview of orders with filters (date range, status, type)
- **Daily Order Report**: Daily breakdown of orders
- **Sales Report**: Revenue, tax, discounts breakdown

#### 12.1.2 Report Features
- **Filters**: Date range, order status, order type, customer
- **Export**: Export reports in various formats (CSV, PDF, etc.) - format TBD
- **Summary Metrics**: Total orders, revenue, tax collected, discounts applied

#### 12.1.3 API Endpoints
- `GET /api/v1/reports/orders/summary` - Order summary report
- `GET /api/v1/reports/orders/daily` - Daily order report
- `GET /api/v1/reports/sales` - Sales report (revenue, tax, discounts)
- `POST /api/v1/reports/export` - Export report (format TBD: CSV, PDF, etc.)

---

## 13) UI/UX Requirements

### 13.1 General Requirements
- **Responsive Design**: Admin portal must support responsive design across all device types:
  - **Desktop** (1920px, 1366px, 1280px and above): Full-featured experience with side navigation, multi-column layouts
  - **Tablet** (768px - 1024px): Optimized layout with collapsible navigation, adjusted column widths
  - **Mobile** (320px - 767px): Mobile-friendly interface with hamburger menu, single-column layouts, touch-optimized controls
  - Layouts should adapt fluidly using CSS media queries and flexible grid systems
  - All features must be accessible and functional on all device sizes
- **Fast Workflows**: Common tasks should be quick (minimal clicks)
- **Clear Navigation**: Intuitive menu structure for accessing all features (responsive navigation menu)
- **Data Tables**: Sortable, filterable tables for lists (products, orders, users, etc.) with responsive table design (horizontal scroll on mobile if needed)
- **Search Functionality**: Quick search for products, orders, users (responsive search interface)

### 13.2 Key Workflows
- **Product Management**: Easy product creation with image upload
- **Order Management**: Quick order lookup and status updates
- **User Management**: Simple user creation and role assignment
- **Store Settings**: Clear configuration interface for store hours, tax, branding

### 13.3 Error Handling
- **Clear Error Messages**: User-friendly error messages for validation failures
- **Confirmation Dialogs**: Confirm destructive actions (delete product, cancel order, etc.)
- **Success Feedback**: Clear confirmation when operations succeed

---

## 14) Data Validation & Business Rules

### 14.1 Product Management
- Product name is required
- Base price must be >= 0
- Product images are required for customer-facing products
- Categories must exist before products can be assigned

### 14.2 Order Management
- Orders can only be modified in certain statuses (rules TBD)
- Order status transitions must be valid (e.g., cannot go from Cancelled to Preparing)
- Only authorized roles can update order status

### 14.3 Store Hours
- Store hours must be configured for each day of week
- Orders placed outside operating hours are rejected (unless Admin/Cashier override)
- Timezone handling uses store's local time

### 14.4 Discounts
- Discount value must be > 0
- Start date must be before end date (if both provided)
- Active discounts are automatically applied during order creation
- **Discount Validation**: Discount validity is checked at **order creation time** (when order is submitted). If a discount expires or becomes inactive between when items are added to the cart and when the order is submitted, the discount will be rejected and order creation will fail with an error message.
- **Discount Locking**: Once an order is successfully created with a discount, the discount amount is **locked** on the order. Even if the discount expires or becomes inactive after order creation, the order's discount amount remains unchanged. This ensures order integrity and prevents retroactive changes to completed orders.

### 14.5 Payments
- Refund amount cannot exceed payment amount
- Refund reason is required
- Can only refund paid payments

---

## 15) Audit & Logging

### 15.1 Audit Trail
All critical operations are logged to `audit_logs`:
- Product creation/updates/deletes
- Order status changes
- Payment recording and refunds
- User creation/updates/deletes
- Role assignments
- Discount creation/updates

### 15.2 Audit Log Fields
- `id`, `store_id`, `actor_user_id`, `entity_type`, `entity_id`, `action`, `before_json`, `after_json`, `created_at`, `ip_address`

---

## 16) Integration Points

### 16.1 Backend APIs
All Admin Portal features are supported by REST APIs (see `requirement.api.summary.md` for complete list).

### 16.2 Database
Admin Portal operations interact with database tables as defined in `requirement.backend.md`:
- `stores`, `store_hours`
- `products`, `categories`, `product_options`, `product_option_values`
- `product_translations`, `category_translations`, `product_option_translations`, `product_option_value_translations`, `discount_translations`, `ui_label_translations` (multi-language support)
- `orders`, `order_items`, `order_item_options`
- `users`, `roles`, `user_roles`
- `dining_tables`, `table_qr_codes`
- `discounts`, `discount_targets`
- `payments`
- `inventory_items`, `inventory_movements`
- `audit_logs`

---

## 17) Open Questions (To Resolve During Implementation)

- Exact UI/UX design and layout
- Detailed workflow for product image upload (drag-and-drop vs file picker)
- Order modification rules (which statuses allow modifications)
- Discount rules (stacking, exclusions, product/category scope)
- Inventory reservation strategy (reserve on order vs reduce on completion)
- Report export formats and detailed report structures
- Role permissions matrix (exact permissions per role)
- Product availability handling (hide vs mark unavailable when out of stock)
- UI label translations (store UI labels, buttons, messages) - stored in backend and served via API
- Language switching UI/UX (language selector placement, persistence)

---

## 18) Future Enhancements (Pro Version)

The following features may be added in Pro version:
- Advanced reporting and analytics
- Customizable receipt templates
- Advanced discount rules (complex stacking, member-only discounts)
- Multi-store management dashboard
- Advanced inventory management (ingredient-level, waste tracking)
- Integration with external systems (accounting, POS)

---

## 19) Summary

The Admin Portal provides comprehensive management capabilities for all aspects of store operations. It serves as the central control panel for store owners and administrators to:

1. **Configure** store settings, hours, branding, and tax
2. **Manage** products, categories, modifiers, and inventory
3. **Oversee** orders, payments, and refunds
4. **Control** user access and permissions
5. **Monitor** store performance through reporting
6. **Support** daily operations with receipt generation and order management

All features are supported by 87 REST API endpoints, ensuring a robust and scalable solution for small stores, coffee shops, and restaurants.

