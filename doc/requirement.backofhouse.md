## MiniStore — BackOfHouse / Process Portal Requirements (Standard)

### 1) Purpose
This document defines the detailed requirements for the **BackOfHouse / Process Portal** of MiniStore Standard (Phase 1). The BackOfHouse Portal is the primary interface for back-of-store staff (kitchen, bar, preparation areas) to view incoming orders, manage preparation workflow, mark orders as ready, and complete fulfillment tasks. It is designed for efficient order fulfillment operations in restaurants, coffee shops, and similar businesses.

### 2) Scope
The BackOfHouse Portal provides operational capabilities for:
- Viewing pending orders (orders in "New" status waiting to be prepared)
- Marking orders as "working" (assigns order to current user, changes status to "Preparing")
- Managing item-level preparation workflow
- Updating item status (start_making → item_done → ready_for_pickup)
- Auto-updating order status to "Pending for Bill" when all items are ready
- Completing fulfillment tasks
- Filtering orders by status, assigned user, prep station
- Multi-language support

### 3) Authentication & Access Control

#### 3.1 Authentication
- **Login**: BackOfHouse staff authenticate using email/username and password
- **Session Management**: JWT token-based authentication with refresh tokens
- **Logout**: Secure logout that invalidates session/token
- **Password Security**: Passwords must be hashed (bcrypt) and meet complexity requirements

#### 3.2 Role-Based Access
- **BackOfHouseStaff Role**: Access to BackOfHouse Portal features (view prep queue, manage fulfillment, update order status)
- **Permissions**: BackOfHouse staff can view orders, mark orders as "working" (auto-assigns to themselves), update item status, and complete fulfillment
- **Order Status Updates**: BackOfHouse staff can mark orders as "working" (changes status to "Preparing"), and system auto-updates to "Pending for Bill" when all items are ready

#### 3.3 API Endpoints
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/me` - Get current user info
- `GET /api/v1/auth/roles` - Get current user's roles and permissions

---

## 4) Prep Queue Management

### 4.1 Prep Queue Overview
The prep queue displays all orders that need to be prepared, organized by status and prep station.

#### 4.1.1 Queue Display
- **Pending Orders**: Display orders in "New" status (pending orders waiting to be prepared)
- **Working Orders**: Display orders currently being worked on by staff (assigned to users)
- **Order List**: Display orders in prep queue with key information:
  - Order number and time
  - Order type (dine-in, takeaway, walk-in)
  - Customer information (if available)
  - Table number (if dine-in)
  - Order items with quantities and item statuses
  - Prep station (kitchen, bar, etc.)
  - Order status
  - Assigned user (who is working on this order)
- **Queue Filters**: Filter orders by:
  - Status (New, Preparing, Pending for Bill, Paid, Completed, Cancelled)
  - Assigned user (show orders assigned to me, or assigned to others)
  - Prep station (kitchen, bar, etc.)
  - Date/time range
  - Order type
- **Queue Sorting**: Sort orders by:
  - Order time (oldest first - default)
  - Priority (if applicable)
  - Table number (for dine-in orders)

#### 4.1.2 Order Details View
- **Order Information**: View complete order details:
  - Order number, date/time, status
  - Customer information (name, phone, email if provided)
  - Table number (if dine-in)
  - Order notes and special instructions
- **Order Items**: Display all items with:
  - Product name and description
  - Quantity
  - Modifiers/options selected
  - Item notes (special instructions)
  - Prep station assignment
  - Item status (if item-level tracking)
- **Pricing Information**: View order pricing (subtotal, discounts, tax, total) - for reference only

#### 4.1.3 API Endpoints
- `GET /api/v1/fulfillment/queue` - Get prep queue (orders to prepare, with filters: status, station)
- `GET /api/v1/orders/{order_id}` - Get order details (with items, options, status)
- `GET /api/v1/orders` - List orders (with filters: store, status, date range, customer)

---

## 5) Order Preparation Workflow

### 5.1 Preparation Process
BackOfHouse staff manage the preparation workflow from order receipt to completion.

#### 5.1.1 Starting Preparation (Mark as "Working")
- **View Pending Orders**: User sees all orders in "New" status (pending orders)
- **Mark Order as "Working"**: User selects an order and marks it as "working"
  - Order status changes to "Preparing"
  - Order is automatically assigned to the current user (the user who marked it as working)
  - System creates or updates fulfillment task with `assigned_to_user_id` set to current user
  - Timestamp tracking: System records when preparation started (`started_at`)
- **Assignment**: When order is marked as "working", it is automatically assigned to the current user
- **Visual Indicator**: Order shows as "Working" and displays the assigned user's name

#### 5.1.2 Task Assignment
- **Auto-Assignment**: When user marks order as "working", order is automatically assigned to that user
- **Assignment Tracking**: Track which staff member is working on which order
- **Reassignment**: Admin/BackOfHouse staff can reassign order to different staff member if needed
- **My Orders View**: User can filter to see only orders assigned to them

#### 5.1.3 Preparation Status
- **Order Status Transitions**: Orders move through statuses:
  - **New**: Order received, not yet started
  - **Preparing**: At least one item is being prepared
  - **Pending for Bill**: All items are ready for pickup, waiting for payment
  - **Paid**: Payment has been processed
  - **Completed**: Order has been picked up/delivered
  - **Cancelled**: Order cancelled before completion

#### 5.1.4 Item-Level Status Tracking (Standard)
- **Item Status Values**: Each order item has its own preparation status:
  - **pending**: Item not yet started
  - **start_making**: Item preparation has started
  - **item_done**: Item preparation is complete
  - **ready_for_pickup**: Item is ready for customer pickup
- **Item Status Workflow**:
  1. Item starts in `pending` status when order is created
  2. Staff marks item as `start_making` when they begin preparing it
  3. Staff marks item as `item_done` when preparation is complete
  4. Staff marks item as `ready_for_pickup` when item is ready for customer
- **Order Status Auto-Update**:
  - When ALL items in an order reach `ready_for_pickup` status, order status automatically changes to **"Pending for Bill"**
  - Cashier portal will show order as "Pending for Bill" and ready for payment
- **Item Prep Stations**: Items can be assigned to different prep stations (kitchen, bar, etc.)
- **Item Timestamps**: System records `started_at`, `completed_at`, and `ready_at` for each item

#### 5.1.5 API Endpoints
- `GET /api/v1/fulfillment/queue` - Get prep queue (pending orders, with filters: status, assigned user)
- `POST /api/v1/orders/{order_id}/fulfillment/start` - Mark order as "working" (start preparing, auto-assign to current user)
- `PUT /api/v1/fulfillment/tasks/{task_id}/assign` - Reassign task to different user (optional)
- `GET /api/v1/fulfillment/tasks/{task_id}` - Get fulfillment task details

---

## 6) Item-Level Status Management

### 6.1 Item Status Workflow
BackOfHouse staff manage the preparation status of each individual item in an order.

#### 6.1.1 Start Making Item
- **After Order is "Working"**: Once order is marked as "working" and assigned to user, user can start preparing individual items
- **Mark Item as Start Making**: Staff marks an item as `start_making` when they begin preparing it
- **Timestamp Recording**: System records `started_at` timestamp for the item
- **Visual Indicator**: Item status is updated in the prep queue display

#### 6.1.2 Mark Item as Done
- **Mark Item as Done**: Staff marks an item as `item_done` when preparation is complete
- **Timestamp Recording**: System records `completed_at` timestamp for the item
- **Visual Indicator**: Item shows as completed in the prep queue

#### 6.1.3 Mark Item as Ready for Pickup
- **Mark Item as Ready**: After preparing an item, staff marks it as `ready_for_pickup` when it's ready for customer
- **Timestamp Recording**: System records `ready_at` timestamp for the item
- **Order Status Auto-Update**: When ALL items in the order reach `ready_for_pickup`, order status automatically changes to **"Pending for Bill"**
- **Cashier Notification**: Cashier portal will show the order as ready and pending for payment
- **Workflow**: User can mark items as ready one by one as they complete preparation

#### 6.1.4 Item Status Display
- **Item Status View**: Display each item's current status (pending, start_making, item_done, ready_for_pickup)
- **Status Progress**: Show visual progress for each item (e.g., color coding, progress bars)
- **Item Details**: Display item name, quantity, modifiers, prep station, and current status

#### 6.1.5 API Endpoints
- `PUT /api/v1/order-items/{item_id}/status` - Update item status (start_making, item_done, ready_for_pickup)
- `GET /api/v1/orders/{order_id}/items` - Get all items with their statuses

---

## 7) Order Completion

### 7.1 Order Completion
When customer picks up order (after payment), staff marks order as "Completed".

#### 7.1.1 Completion Process
- **Mark as Completed**: Staff marks order as "Completed" when customer picks up (order must be in "Paid" status)
- **Completion Timestamp**: System records when order was completed (`completed_at`)
- **Status Update**: Order status changes to "Completed"
- **Fulfillment Task**: Fulfillment task is marked as completed

#### 7.1.2 Completion Tracking
- **Completion History**: Track when orders were completed
- **Completion Reports**: View completed orders for reporting/analytics

#### 7.1.3 API Endpoints
- `PUT /api/v1/fulfillment/tasks/{task_id}/complete` - Mark order as completed
- `PUT /api/v1/orders/{order_id}/status` - Update order status (alternative method)

---

## 8) Cancelling Fulfillment Tasks

### 8.1 Task Cancellation
Staff can cancel fulfillment tasks if order is cancelled or cannot be fulfilled.

#### 8.1.1 Cancellation Process
- **Cancel Task**: Staff cancels fulfillment task if order is cancelled
- **Cancellation Reason**: System may track reason for cancellation (implementation TBD)
- **Status Update**: Fulfillment task status changes to "Cancelled"
- **Order Status**: Order status may also be updated to "Cancelled" (workflow TBD)

#### 8.1.2 API Endpoints
- `PUT /api/v1/fulfillment/tasks/{task_id}/cancel` - Cancel fulfillment task

---

## 9) Prep Station Management

### 9.1 Prep Stations
Orders and items can be assigned to different prep stations (e.g., kitchen, bar) for efficient workflow.

#### 9.1.1 Prep Station Assignment
- **Station Assignment**: Orders/items can be assigned to prep stations (kitchen, bar, etc.)
- **Station Filtering**: Filter prep queue by prep station
- **Station Display**: Display which station each order/item is assigned to

#### 9.1.2 Prep Station Workflow
- **Kitchen Orders**: Food items prepared in kitchen
- **Bar Orders**: Beverage items prepared at bar
- **Mixed Orders**: Orders with items from multiple stations

#### 9.1.3 Database Support
- **Order Items**: `order_items.prep_station` field stores prep station assignment
- **Fulfillment Tasks**: Tasks can be filtered by prep station

---

## 10) Order Status Management

### 10.1 Status Updates
BackOfHouse staff can update order status as part of fulfillment workflow.

#### 10.1.1 Status Transitions
- **Valid Transitions**:
  - New → Preparing (when first item starts)
  - Preparing → Pending for Bill (auto-update when all items ready)
  - Pending for Bill → Paid (when payment processed by cashier)
  - Paid → Completed (when customer picks up)
  - Any status → Cancelled (if order cancelled)
- **Status Validation**: System validates status transitions server-side
- **Status History**: View order status change history with timestamps
- **Auto-Updates**: Order status automatically updates based on item status (all items ready → Pending for Bill)

#### 10.1.2 Status Update Workflow
1. Order created (status: New, all items: pending)
2. Staff starts preparing items (status: Preparing, items: start_making)
3. Staff completes items (items: item_done)
4. Staff marks items ready (items: ready_for_pickup)
5. When ALL items ready → Order status auto-updates to "Pending for Bill"
6. Cashier processes payment → Order status changes to "Paid"
7. Customer picks up → Order status changes to "Completed"

#### 10.1.3 API Endpoints
- `PUT /api/v1/orders/{order_id}/status` - Update order status (New → Preparing → Pending for Bill → Paid → Completed/Cancelled)
- `GET /api/v1/orders/{order_id}/status` - Get order status history

---

## 11) Multi-Language Support

### 11.1 Language Configuration
BackOfHouse staff can switch language for better understanding of order items.

#### 11.1.1 Supported Languages
- **English (en)**: Default language
- **French (fr)**: Optional
- **Chinese (zh)**: Optional

#### 11.1.2 Language Switching
- **Language Selector**: UI element to switch language
- **Language Persistence**: Selected language persists during session (stored in browser)
- **Immediate Effect**: Language change applies immediately to all UI elements

#### 11.1.3 Translated Content
- **Product Names**: Display product names in selected language
- **Category Names**: Display category names in selected language
- **UI Labels**: All buttons, labels, messages displayed in selected language
- **Modifiers/Options**: Product modifiers and option values displayed in selected language

#### 11.1.4 Fallback Logic
- **Default Language**: If translation missing for selected language, system falls back to English (default)
- **Translation Availability**: System uses translations if available, otherwise uses default language content

#### 11.1.5 API Endpoints
- `GET /api/v1/stores/{store_id}/languages` - Get supported languages
- `GET /api/v1/products?language={lang}` - Get products in specified language
- `GET /api/v1/categories?language={lang}` - Get categories in specified language
- `GET /api/v1/stores/{store_id}/ui-labels?language={lang}` - Get UI labels in specified language

---

## 12) UI/UX Requirements

### 12.1 General Requirements
- **Responsive Design**: BackOfHouse portal must support responsive design across all device types:
  - **Desktop** (1920px, 1366px, 1280px and above): Full-featured experience with multi-column order queue, detailed item views
  - **Tablet** (768px - 1024px): Optimized layout with touch-friendly status buttons, adjusted queue layout, suitable for kitchen/bar tablet mounts
  - **Mobile** (320px - 767px): Mobile-friendly interface with single-column queue, large status buttons, simplified item views
  - Layouts should adapt fluidly using CSS media queries and flexible grid systems
  - All features must be accessible and functional on all device sizes
- **Fast Performance**: Optimized for speed (quick status updates, fast queue refresh)
- **Touch-Friendly**: Large buttons and touch targets (minimum 44x44px) for tablet and mobile devices
- **Clear Display**: Easy-to-read order information, large text for kitchen/bar environments (responsive typography)
- **Real-time Updates**: Queue updates in real-time as orders come in and status changes

### 12.2 Key Workflows
- **View Queue**: Open portal → View prep queue → See incoming orders
- **Start Preparation**: Select order → Start preparing → Assign to staff
- **Mark Ready**: Complete preparation → Mark as ready → Order appears in ready queue
- **Complete Order**: Customer picks up → Mark as completed → Order removed from active queue

### 12.3 Error Handling
- **Clear Error Messages**: User-friendly error messages for validation failures
- **Confirmation Dialogs**: Confirm status changes (mark ready, complete order)
- **Success Feedback**: Clear confirmation when operations succeed
- **Status Validation**: Prevent invalid status transitions with clear error messages

### 12.4 Performance Requirements
- **Fast Queue Refresh**: Prep queue should update quickly (< 1 second)
- **Quick Status Updates**: Status changes should be fast (< 500ms)
- **Real-time Sync**: Queue should reflect latest order status across all devices

---

## 13) Data Validation & Business Rules

### 13.1 Order Preparation
- Order must exist before fulfillment task can be created
- Only orders in "New" or "Preparing" status can be started
- Fulfillment task must be assigned to valid user (if assignment enabled)

### 13.2 Status Transitions
- Status transitions must be valid (e.g., cannot go from Cancelled to Preparing)
- Only authorized roles can update order status
- Status changes must be logged to audit trail

### 13.3 Fulfillment Tasks
- Fulfillment task must reference valid order
- Task assignment must reference valid user
- Timestamps must be recorded for key transitions (started, ready, completed)

---

## 14) Integration Points

### 14.1 Backend APIs
All BackOfHouse Portal features are supported by REST APIs (see `requirement.api.summary.md` for complete list).

### 14.2 Database
BackOfHouse Portal operations interact with database tables as defined in `requirement.backend.md`:
- `orders`, `order_items`, `order_item_options`
- `fulfillment_tasks` (prep queue)
- `products`, `categories`, `product_options`, `product_option_values`
- `product_translations`, `category_translations`, `product_option_translations`, `product_option_value_translations`, `ui_label_translations` (multi-language support)
- `stores`, `store_hours`
- `dining_tables` (for dine-in orders)
- `audit_logs` (for status change tracking)

---

## 15) Open Questions (To Resolve During Implementation)

- Exact UI/UX design and layout (kitchen display system style vs traditional list view)
- Item-level preparation tracking (track each item separately vs order-level only)
- Prep station configuration (how are stations defined and managed)
- Real-time updates mechanism (WebSocket, polling, or push notifications)
- Order priority system (first-in-first-out vs priority-based)
- Promised ready time tracking and alerts
- Multi-station order coordination (orders with items from multiple stations)
- Keyboard shortcuts and hotkeys for fast status updates
- Sound/visual alerts for new orders (if applicable)
- Order grouping by table (for dine-in orders)
- Batch item status updates (mark multiple items at once)

---

## 16) Summary

The BackOfHouse / Process Portal provides essential fulfillment capabilities for back-of-store staff to:
1. **View Prep Queue**: See all incoming orders that need to be prepared
2. **Manage Preparation**: Start preparation, assign tasks, track progress
3. **Mark Ready**: Indicate when orders are ready for customer pickup
4. **Complete Orders**: Mark orders as completed when customers pick up
5. **Filter by Station**: Organize workflow by prep station (kitchen, bar, etc.)
6. **Update Status**: Manage order status transitions throughout fulfillment process
7. **Support Multi-Language**: Switch language for better understanding of order items

All features are supported by REST APIs, ensuring a robust and scalable solution for order fulfillment operations in restaurants, coffee shops, and similar businesses.
