## MiniStore — Cashier Portal Requirements (Standard)

### 1) Purpose
This document defines the detailed requirements for the **Cashier Portal** of MiniStore Standard (Phase 1). The Cashier Portal is the primary interface for cashiers to create orders on behalf of walk-in customers, process payments, generate receipts, and handle refunds/voids. It is designed for fast, efficient in-store operations similar to a supermarket cashier system.

### 2) Scope
The Cashier Portal provides operational capabilities for:
- Order creation and management for walk-in customers
- **Pending Orders**: Workflow view of in-progress orders (New, Preparing, Pending for Bill) with item and order status updates, and Pay when ready for bill
- Product search and selection
- Payment processing (cash, card, other)
- Receipt generation (plain text for receipt printers, HTML for web display)
- Refund and void processing
- Order lookup and status viewing
- Multi-language support

### 3) Authentication & Access Control

#### 3.1 Authentication
- **Login**: Cashiers authenticate using email/username and password
- **Session Management**: JWT token-based authentication with refresh tokens
- **Logout**: Secure logout that invalidates session/token
- **Password Security**: Passwords must be hashed (bcrypt) and meet complexity requirements

#### 3.2 Role-Based Access
- **Cashier Role**: Access to Cashier Portal features (order creation, payment processing, refunds/voids)
- **Permissions**: Cashiers can create orders, process payments, handle refunds/voids, and view orders
- **Store Hours**: The Cashier Portal sends `ignore_store_hours: true` when creating orders so store hours do not block; if the cashier can place an order, the store is considered open.

#### 3.3 API Endpoints
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/me` - Get current user info
- `GET /api/v1/auth/roles` - Get current user's roles and permissions

---

## 4) Order Creation & Management

### 4.1 Order Creation Workflow
Cashiers create orders on behalf of walk-in customers who order at the counter.

#### 4.1.1 Order Types Supported
- **Walk-in / Counter Purchase**: Customer orders at counter, waits for immediate pickup (no table_id, no customer_email required)
- **Takeaway**: Customer provides email for takeout order (customer_email required, table_id is NULL)
- **Dine-in**: Customer provides table number for dine-in order (table_id required, must reference existing table)

#### 4.1.2 Order Modification After Items Ready
- **Add Items When Ready**: If all items in an order are ready for pickup (order status is "Pending for Bill"), cashier can still add new items to the order
- **Status Auto-Update**: When new items are added to an order in "Pending for Bill" status, order status automatically changes back to "Preparing" (since new items need to be prepared)
- **Workflow**: 
  1. Order reaches "Pending for Bill" (all items ready)
  2. Customer wants to add more items
  3. Cashier adds new items to order
  4. Order status changes to "Preparing"
  5. BackOfHouse staff prepares new items
  6. When all items (including new ones) are ready, order status changes back to "Pending for Bill"

#### 4.1.2 Order Creation Methods
- **Single Request Method**: Create order with all items in a single request (recommended for efficiency)
- **Incremental Method**: Create order first, then add items incrementally using order item APIs (useful for complex orders or when customer is still deciding)

#### 4.1.3 Order Information
- **Customer Information** (optional):
  - Customer name (optional)
  - Customer phone (optional)
  - Customer email (required for takeaway orders)
- **Order Notes**: Special instructions or notes for the order
- **Table Number**: For dine-in orders (must reference existing table)
- **Store Hours Override**: Cashier can include `ignore_store_hours=true` to bypass store hours validation (for special circumstances)

#### 4.1.4 Order Items
- **Add Items**: Add products with quantities, modifiers/options, and item notes
- **Update Items**: Modify item quantity, options, or notes
- **Remove Items**: Remove items from order
- **Item Notes**: Add special instructions for individual items (e.g., "no onions", "extra hot")

#### 4.1.5 Pricing & Calculations
- **Automatic Calculation**: System automatically calculates:
  - Item subtotals (base price + modifier price deltas)
  - Order subtotal
  - Discounts (if applicable)
  - Tax amount (based on store tax rate)
  - Total amount
- **Discount Application**: Cashier can apply eligible discounts to order
- **Real-time Updates**: Pricing updates in real-time as items are added/removed/modified

#### 4.1.6 Unpaid on Submit
- **Payment not required at create**: Cashiers submit orders without payment. Payment is collected when the order reaches **Pending for Bill** (e.g. from Pending Orders or Order detail). See §9.2.4.

#### 4.1.7 API Endpoints
- `POST /api/v1/orders` - Create new order (with all items, discounts, tax calculation). **Payment is not required**; order is created in status New. The Cashier Portal sends `ignore_store_hours: true` so store hours do not block.
- `GET /api/v1/orders/{order_id}` - Get order details (with items, options, status)
- `GET /api/v1/orders` - List orders (with filters: store, status, date range, customer)
- `PUT /api/v1/orders/{order_id}` - Update order (notes, customer info)
- `DELETE /api/v1/orders/{order_id}` - Cancel order
- `POST /api/v1/orders/{order_id}/items` - Add item to order (with options/modifiers)
- `PUT /api/v1/order-items/{item_id}` - Update order item (quantity, options, notes)
- `DELETE /api/v1/order-items/{item_id}` - Remove item from order

---

## 5) Product Search & Selection

### 5.1 Product Browsing
Cashiers need fast access to products for order creation.

#### 5.1.1 Product Search
- **Quick Search**: Fast product search by name, SKU, or category
- **Search Results**: Display products with name, price, image, availability
- **Real-time Search**: Search results update as cashier types
- **Keyboard Shortcuts**: Support keyboard navigation for efficiency

#### 5.1.2 Product Display
- **Product List**: Display products in grid or list view
- **Product Details**: Show product name, description, price, image, modifiers/options
- **Availability**: Indicate if product is available (active, in stock)
- **Category Filtering**: Filter products by category for faster selection

#### 5.1.3 Product Selection
- **Add to Order**: Click/tap product to add to current order
- **Quick Add**: Add product with default options quickly
- **Customize**: Add product with modifiers/options selected
- **Quantity Selection**: Set quantity when adding product

#### 5.1.4 Multi-Language Support
- **Language Switching**: Cashiers can switch language (English, French, Chinese)
- **Translated Content**: Product names, categories, and UI labels displayed in selected language
- **Language Persistence**: Selected language persists during session

#### 5.1.5 API Endpoints
- `GET /api/v1/products` - List products (with filters: store, category, active, search, language=en|fr|zh)
- `GET /api/v1/products/{product_id}` - Get product details (with options/modifiers, image, language parameter)
- `GET /api/v1/categories` - List categories (with filters: store, active, language=en|fr|zh)
- `GET /api/v1/products/{product_id}/options` - Get product options/modifiers (with language parameter)
- `GET /api/v1/stores/{store_id}/ui-labels` - Get all UI labels for store (with language parameter)

---

## 6) Payment Processing

### 6.1 Payment Recording
Cashiers record payments for orders after order is created and submitted.

#### 6.1.1 Payment Methods
- **Cash**: Record cash payment
- **Card**: Record card payment (card processing integration is Pro feature; Standard records payment status only)
- **Other**: Record other payment methods (e.g., mobile payment, gift card)

#### 6.1.2 Payment Information
- **Payment Amount**: Amount paid (can be full or partial)
- **Payment Method**: Cash, card, or other
- **Payment Reference**: Optional reference number (e.g., transaction ID, receipt number)
- **Payment Status**: Recorded as "paid" when payment is complete
- **Order Status Update**: Order status automatically changes to "Paid" when payment is processed

#### 6.1.3 Payment Workflow
1. Order is created and submitted (status: New)
2. BackOfHouse staff prepares items (status: Preparing)
3. When all items are ready, order status changes to "Pending for Bill"
4. Cashier processes payment (customer pays)
5. Cashier records payment in system
6. Payment status updated to "paid" and order status changes to "Paid"
7. Receipt generated for customer
8. Order is ready for customer pickup

#### 6.1.4 Partial Payments
- **Multiple Payments**: Support multiple partial payments for a single order
- **Payment Tracking**: Track each payment separately
- **Balance Calculation**: System calculates remaining balance after each payment

#### 6.1.5 API Endpoints
- `POST /api/v1/orders/{order_id}/payments` - Record payment (status, method, amount)
- `GET /api/v1/orders/{order_id}/payments` - Get payment history for order
- `GET /api/v1/payments/{payment_id}` - Get payment details

---

## 7) Receipt Generation

### 7.1 Receipt Formats
Cashiers can generate receipts for customers in plain text format for receipt printers.

#### 7.1.1 Receipt Types
- **Plain Text Receipt (Primary)**: For printing on thermal receipt printers
  - Optimized for receipt printer widths: 58mm (48 chars), 80mm (64 chars), or 112mm (80 chars)
  - Formatted with proper alignment, separators, and line wrapping
- **HTML Receipt (Secondary)**: For display on screen (customer can view on cashier's screen or their own device)
  - Wraps plain text receipt in HTML for web display

#### 7.1.2 Receipt Content
- Store name and contact information (address, phone, email)
- Order number and date/time
- Order items with quantities, prices, and modifiers/options
- Subtotal, discounts (if any), tax amount, and total
- Payment information (method, amount, status)
- Customer information (if provided: name, email, phone)
- Table number (if dine-in order)

#### 7.1.3 Multi-Language Receipts
- **Language Selection**: Cashier can generate receipt in selected language (English, French, Chinese)
- **Language Parameter**: Include `language=en|fr|zh` parameter in receipt API request
- **Translated Content**: Product names, labels, messages displayed in selected language (if translations available)

#### 7.1.4 Receipt Workflow
1. Order is created and payment is processed
2. Cashier generates receipt (plain text for printing or HTML for display)
3. Receipt printed on receipt printer or displayed on screen for customer
4. Customer receives receipt

#### 7.1.5 API Endpoints
- `GET /api/v1/orders/{order_id}/receipt?format=text&printer_width={width}&language={lang}` - Generate plain text receipt for receipt printer (default format)
  - `format`: `text` (default) or `html`
  - `printer_width`: Optional printer width in mm (58, 80, or 112). If not specified, uses store's `receipt_printer_width` setting
  - `language`: Optional language parameter (en, fr, zh)
- `GET /api/v1/orders/{order_id}/receipt?format=html&language={lang}` - Generate HTML receipt for web display
- **Receipt Printer Format**: Receipt width is determined by `printer_width` parameter or store's receipt printer width setting (58mm/80mm/112mm).

---

## 8) Refunds & Voids

### 8.1 Refund Processing
Cashiers can process refunds for payments that have been completed.

#### 8.1.1 Refund Types
- **Full Refund**: Refund entire payment amount
- **Partial Refund**: Refund portion of payment amount
- **Multiple Partial Refunds**: Process multiple partial refunds (sum cannot exceed original payment amount)

#### 8.1.2 Refund Requirements
- **Refund Reason**: Must provide reason for refund (required for audit)
- **Payment Status**: Can only refund payments that are in "paid" status
- **Authorization**: Only Cashier and Admin roles can process refunds
- **Audit Trail**: All refunds logged with user, timestamp, reason, amount

#### 8.1.3 Refund Workflow
1. Cashier identifies order/payment to refund
2. Cashier selects refund type (full or partial)
3. Cashier enters refund amount (if partial)
4. Cashier provides refund reason (required)
5. System processes refund and updates payment status
6. System logs refund to audit trail
7. Receipt can be generated showing refund information

#### 8.1.4 Refund Business Rules
- Can only refund paid payments
- Refund amount cannot exceed payment amount
- Multiple partial refunds allowed (sum cannot exceed original payment amount)
- Refunded orders should be marked appropriately (order status may need update)

#### 8.1.5 API Endpoints
- `GET /api/v1/orders/{order_id}/payments` - Get payment history for order
- `GET /api/v1/payments/{payment_id}` - Get payment details
- `POST /api/v1/payments/{payment_id}/refund` - Process refund (full or partial, requires reason)

---

### 8.2 Void Processing
Cashiers can void payments that have not been completed.

#### 8.2.1 Void Requirements
- **Void Reason**: Must provide reason for void (required for audit)
- **Payment Status**: Can only void payments that are in "unpaid" status
- **Authorization**: Only Cashier and Admin roles can void payments
- **Audit Trail**: All voids logged with user, timestamp, reason

#### 8.2.2 Void Workflow
1. Cashier identifies payment to void
2. Cashier provides void reason (required)
3. System processes void and updates payment status to "voided"
4. System logs void to audit trail

#### 8.2.3 API Endpoints
- `POST /api/v1/payments/{payment_id}/void` - Void payment (requires reason)

---

## 9) Order Lookup, Status & Pending Orders

### 9.1 Order Lookup
Cashiers need to find orders quickly for various purposes (payment, refund, status check).

#### 9.1.1 Search Methods
- **Order Number**: Search by order number (e.g., ORD-2024-01-15-14-30-25-42)
- **Customer Information**: Search by customer name, phone, or email
- **Date Range**: Filter orders by date range
- **Status Filter**: Filter orders by status (New, Preparing, Pending for Bill, Paid, Completed, Cancelled)
- **Ready Orders Filter**: Filter to show only orders with "Pending for Bill" status (ready for payment)

#### 9.1.2 Order Details
- **Order Information**: Order number, date/time, status, type
- **Customer Information**: Name, phone, email (if provided)
- **Order Items**: Products, quantities, modifiers, prices
  - **Item Status Display**: Show each item's preparation status:
    - **pending**: Item not yet started
    - **start_making**: Item preparation in progress
    - **item_done**: Item preparation complete
    - **ready_for_pickup**: Item ready for customer
  - **Visual Indicators**: Color coding or icons to show item status at a glance
- **Pricing Breakdown**: Subtotal, discounts, tax, total
- **Payment Information**: Payment method, amount, status
- **Order Notes**: Special instructions or notes

#### 9.1.3 Order Status
- **Status Viewing**: View current order status (New, Preparing, Pending for Bill, Paid, Completed, Cancelled)
- **Pending for Bill Status**: 
  - Order shows as "Pending for Bill" when ALL items are ready for pickup
  - Cashier can see this status and proceed with payment processing
  - Order is ready for customer pickup after payment
- **Paid Status**: Order shows as "Paid" after payment is processed
- **Status History**: View order status change history (if available)
- **Status Updates (Cashier)**: Cashiers can update **order status** and **order item status** from the **Pending Orders** page to support the preparation workflow (see §9.2).

#### 9.1.4 API Endpoints
- `GET /api/v1/orders` - List orders (with filters: store, status, status_in, date range, customer, include_items)
- `GET /api/v1/orders/{order_id}` - Get order details (with items, options, status)
- `GET /api/v1/orders/{order_id}/status` - Get order status history (if available)
- `PUT /api/v1/orders/{order_id}/status` - Update order status (body: `{ "status": "New"|"Preparing"|"Pending for Bill" }`)
- `PUT /api/v1/orders/{order_id}/items/{item_id}/status` - Update order item status (body: `{ "status": "pending"|"start_making"|"item_done"|"ready_for_pickup" }`)

---

### 9.2 Pending Orders Page

A dedicated **Pending Orders** page gives cashiers a workflow view of in-progress orders (New, Preparing, Pending for Bill) with per-item and per-order status updates.

#### 9.2.1 Purpose
- View all pending (not yet Paid/Completed/Cancelled) orders in one place
- Update **order item status** for each line: Placed order → Preparing → Ready for pickup → Done
- Update **order status** (New, Preparing, Pending for Bill)
- When an order is **Pending for Bill** (all items ready), show a **Pay** button to process payment

#### 9.2.2 Item Status Labels (to backend values)
| UI Label         | Backend value   |
|------------------|-----------------|
| Placed order     | `pending`       |
| Preparing        | `start_making`  |
| Ready for pickup | `ready_for_pickup` |
| Done             | `item_done`     |

#### 9.2.3 Layout
- **Order cards** in a grid or list: order number, order place time, order status (with selector to update)
- **Per order**: list of items; each item shows product name and **item status** (with selector to update)
- **Pay button**: visible when order status is **Pending for Bill** (not yet paid); links to Order detail to apply discount and record payment

#### 9.2.4 Unpaid on Submit
- Cashiers may **submit orders without payment**. Payment is collected later when the order reaches **Pending for Bill** (e.g. from Pending Orders or Order detail).

#### 9.2.5 API Endpoints (Pending Orders)
- `GET /api/v1/orders` - List with `status_in=New,Preparing,Pending for Bill` and `include_items=true` to load orders with items
- `PUT /api/v1/orders/{order_id}/status` - Update order status
- `PUT /api/v1/orders/{order_id}/items/{item_id}/status` - Update order item status

---

## 10) Discount Management

### 10.1 Discount Application
Cashiers can apply discounts to orders during order creation.

#### 10.1.1 Discount Types
- **Percentage Discount**: Apply percentage off (e.g., 10% off)
- **Fixed Amount Discount**: Apply fixed amount off (e.g., $5 off)

#### 10.1.2 Discount Application
- **Eligible Discounts**: System shows eligible discounts for the order
- **Manual Application**: Cashier can manually apply discounts using discount code or selection
- **Automatic Application**: Active discounts may be automatically applied during order creation (workflow TBD)
- **Discount Validation**: System validates discount eligibility at **order creation time** (when order is submitted):
  - Discount must be active (`is_active = true`)
  - Discount must be within valid date range (current time must be between `start_at` and `end_at` if set)
  - Discount must match product/category scope (if applicable)
  - Discount value must be > 0
- **Expiration Handling**: If a discount expires or becomes inactive between when items are added to the cart and when the order is submitted, the discount will be **rejected** and order creation will fail with an error message (e.g., "Discount has expired"). This ensures that customers cannot use expired discounts even if they had the discount in their cart before it expired.
- **Discount Locking**: Once an order is successfully created with a discount, the discount amount is **locked** on the order. Even if the discount expires or becomes inactive after order creation, the order's discount amount remains unchanged. This ensures order integrity.

#### 10.1.3 Discount Display
- **Discount List**: Display available discounts with name, type, value
- **Applied Discounts**: Show applied discounts on order with amount saved
- **Discount Removal**: Remove applied discounts if needed

#### 10.1.4 API Endpoints
- `GET /api/v1/discounts` - List discounts (with filters: store, active, date range)
- `GET /api/v1/discounts/{discount_id}` - Get discount details
- `POST /api/v1/discounts/{discount_id}/apply` - Apply discount to order (if applicable)

---

## 11) Store Hours

### 11.1 Store Hours Validation
System validates that orders can only be placed during operating hours.

#### 11.1.1 Store Hours Check
- **Automatic Validation**: System checks store hours before allowing order creation
- **Validation Rules**: 
  - Check `stores.is_open` flag (if false, reject order)
  - Check current day's `store_hours` (if closed or outside hours, reject order)
- **Error Messages**: Clear error message if order is placed outside operating hours

#### 11.1.2 Cashier Portal: No Override
- **Principle**: If the cashier is allowed to place an order, the store is considered open. The Cashier Portal does not expose an "Override store hours" control.
- **Cashier behavior**: The Cashier Portal does not send `ignore_store_hours` when creating orders; store hours validation always applies. The `ignore_store_hours` parameter may exist in the API for other clients (e.g. Admin, integrations) but is not used by the Cashier Portal.

#### 11.1.3 Store Status
- **Store Status Check**: Cashier can check if store is currently open
- **Quick Toggle**: Admin can quickly close store using `is_open` flag (emergency closure)

#### 11.1.4 API Endpoints
- `GET /api/v1/stores/{store_id}/is-open` - Check if store is currently open
- `POST /api/v1/orders` - Create order. Cashier Portal sends `ignore_store_hours: true`.

---

## 12) Multi-Language Support

### 12.1 Language Configuration
Cashiers can switch language for better customer service.

#### 12.1.1 Supported Languages
- **English (en)**: Default language
- **French (fr)**: Optional
- **Chinese (zh)**: Optional

#### 12.1.2 Language Switching
- **Language Selector**: UI element to switch language
- **Language Persistence**: Selected language persists during session (stored in browser)
- **Immediate Effect**: Language change applies immediately to all UI elements

#### 12.1.3 Translated Content
- **Product Names**: Display product names in selected language
- **Category Names**: Display category names in selected language
- **UI Labels**: All buttons, labels, messages displayed in selected language
- **Modifiers/Options**: Product modifiers and option values displayed in selected language
- **Receipts**: Receipts can be generated in selected language

#### 12.1.4 Fallback Logic
- **Default Language**: If translation missing for selected language, system falls back to English (default)
- **Translation Availability**: System uses translations if available, otherwise uses default language content

#### 12.1.5 API Endpoints
- `GET /api/v1/stores/{store_id}/languages` - Get supported languages
- `GET /api/v1/products?language={lang}` - Get products in specified language
- `GET /api/v1/categories?language={lang}` - Get categories in specified language
- `GET /api/v1/stores/{store_id}/ui-labels?language={lang}` - Get UI labels in specified language

---

## 13) UI/UX Requirements

### 13.1 General Requirements
- **Responsive Design**: Cashier portal must support responsive design across all device types:
  - **Desktop** (1920px, 1366px, 1280px and above): Full-featured experience with multi-column product grid, side-by-side order and payment panels
  - **Tablet** (768px - 1024px): Optimized layout with touch-friendly buttons, adjusted grid layouts, stacked panels on smaller tablets
  - **Mobile** (320px - 767px): Mobile-friendly interface with single-column layout, large touch targets, simplified navigation
  - Layouts should adapt fluidly using CSS media queries and flexible grid systems
  - All features must be accessible and functional on all device sizes
- **Fast Performance**: Optimized for speed (fast product search, quick order submission)
- **Touch-Friendly**: Large buttons and touch targets (minimum 44x44px) for tablet and mobile devices
- **Keyboard Support**: Keyboard shortcuts and navigation for efficiency (desktop focus)
- **Clear Navigation**: Intuitive interface for common tasks (responsive navigation)

### 13.2 Key Workflows
- **Order Creation**: Fast product search → Add items → Apply discounts → Submit order (or Submit order with paid)
- **Pending Orders**: View in-progress orders → Update item and order status → Pay when Pending for Bill
- **Payment Processing**: Select order → Process payment → Generate receipt
- **Refund Processing**: Find order → Select payment → Enter refund details → Process refund
- **Order Lookup**: Quick search by order number or customer info → View order details

### 13.3 Error Handling
- **Clear Error Messages**: User-friendly error messages for validation failures
- **Confirmation Dialogs**: Confirm destructive actions (cancel order, process refund)
- **Success Feedback**: Clear confirmation when operations succeed
- **Validation Feedback**: Real-time validation feedback for form inputs

### 13.4 Performance Requirements
- **Fast Product Search**: Product search should be fast (< 500ms for typical searches)
- **Quick Order Submission**: Order submission should be fast (< 1 second)
- **Real-time Updates**: Pricing and totals update in real-time as items are added/modified

---

## 14) Data Validation & Business Rules

### 14.1 Order Creation
- Order must have at least one item
- Table ID must reference existing table (if dine-in order)
- Customer email required for takeaway orders
- Store hours: not enforced for cashier order creation (Cashier Portal sends `ignore_store_hours: true`)
- Tax calculation must be accurate

### 14.2 Payment Processing
- Payment amount cannot exceed order total (unless partial payment)
- Payment method must be specified
- Payment status must be updated correctly
- Multiple partial payments allowed (sum cannot exceed order total)

### 14.3 Refunds & Voids
- Refund reason is required
- Can only refund paid payments
- Refund amount cannot exceed payment amount
- Void reason is required
- Can only void unpaid payments

### 14.4 Discount Application
- Discount must be active (`is_active = true`)
- Discount must be within date range (if applicable) - validation occurs at order creation time
- Discount must match product/category scope (if applicable)
- Discount value must be > 0
- **Expiration Handling**: Discount validity is checked at the moment the order is created. If a discount expires or becomes inactive between cart creation and order submission, the discount will be rejected and order creation will fail.
- **Discount Locking**: Once an order is created with a discount, the discount amount is locked and will not change even if the discount expires later.

---

## 15) Integration Points

### 15.1 Backend APIs
All Cashier Portal features are supported by REST APIs (see `requirement.api.summary.md` for complete list).

### 15.2 Database
Cashier Portal operations interact with database tables as defined in `requirement.backend.md`:
- `stores`, `store_hours`
- `products`, `categories`, `product_options`, `product_option_values`
- `product_translations`, `category_translations`, `product_option_translations`, `product_option_value_translations`, `ui_label_translations` (multi-language support)
- `orders`, `order_items`, `order_item_options`
- `dining_tables` (for dine-in orders)
- `discounts`, `discount_targets`
- `payments`
- `audit_logs` (for refund/void tracking)

---

## 16) Open Questions (To Resolve During Implementation)

- Exact UI/UX design and layout
- Product search algorithm and ranking
- Discount auto-application workflow (auto vs manual)
- Order modification rules (which statuses allow modifications)
- Keyboard shortcuts and hotkeys
- Receipt printing workflow (direct print vs download)
- Payment method selection UI/UX
- Refund confirmation workflow
- Multi-language UI/UX (language selector placement, persistence)

---

## 17) Summary

The Cashier Portal provides essential operational capabilities for in-store cashiers to:
1. **Create Orders**: Quickly create orders for walk-in customers with product search and selection (with or without immediate payment)
2. **Pending Orders**: View in-progress orders (New, Preparing, Pending for Bill), update item and order status, and Pay when ready for bill
3. **Process Payments**: Record payments (cash, card, other) and handle payment processing
4. **Generate Receipts**: Create receipts in plain text (for receipt printers) and HTML (for web display) formats with multi-language support
5. **Handle Refunds/Voids**: Process refunds and void payments with proper authorization and audit tracking
6. **Lookup Orders**: Find orders quickly by order number, customer info, or date range
7. **Support Multi-Language**: Switch language for better customer service

The Cashier Portal sends `ignore_store_hours: true` when creating orders so store hours do not block (if the cashier can place an order, the store is considered open).

All features are supported by REST APIs, ensuring a robust and scalable solution for in-store cashier operations.

