
## MiniStore — High-Level Requirements (Main)

### 1) Purpose
MiniStore is a lightweight retail ordering and in-store operation system that supports defining products, placing orders, and fulfilling them. The initial release targets the **Standard (free) version**, with a roadmap to a **Pro version** with additional capabilities.

### 2) Editions / Product Versions
- **Standard (Free)**: core features required for a small store to manage products and take/fulfill orders.
- **Pro (Paid, future)**: includes advanced features such as **payments**, **product customization**, **membership/loyalty**, and other premium capabilities.

**Guiding rule**
- Some **basic features are shared** by both editions.
- All **Pro-only features must be optional** and must not block Standard flows.

### 3) Release Approach
- **Phase 1**: Implement **Standard** end-to-end across **Admin, Cashier, and Inventory portals** and backend services. Customer Order Portal is deferred to future phase.
- **Phase 2**: Implement Customer Order Portal (in-store self-ordering functionality).
- **Phase 3+**: Add Pro features incrementally while keeping Standard stable.

### 4) System Overview (Standard)
The Standard version (Phase 1) includes three main subsystems/portals for initial release. The Customer Order Portal will be implemented in a future phase.

#### 4.1 Admin Portal (Standard)
Focus: store configuration and management.
- **Product management**: create/update/disable products, categories, pricing, availability. **Product images**: upload and manage product images (required for customer ordering experience).
- **Multi-language support**: manage translations for products, categories, and store labels. **Supported languages**: English (default), French, Chinese. Admin can configure translations for product names, descriptions, category names, and store UI labels.
- **Discount management**: define and apply discounts (rules TBD).
- **Order management**: view/update order states, basic issue handling.
- **User management**: manage system users (roles/permissions TBD).
- **Table management**: create/update/disable dining tables for dine-in ordering. Tables must be defined before customers can use QR codes or table numbers to place orders.
- **Store hours**: configure operating hours (days of week, open/close times). System should validate that orders can only be placed during operating hours (configurable enforcement).
- **Branding**: customize store **icon** (favicon), **logo**, **background picture**, and **theme** (colors, fonts) for customer-facing portals.
- **Reporting**: run **order reports** (basic filters/exports TBD).
- **Receipt generation**: generate and view receipts for orders (HTML for display, PDF for printing).

#### 4.2 Customer Order Portal (Future / To Be Done)
**Status**: Deferred to future phase. Focus for Phase 1 is on Admin, Cashier, and Inventory portals.

**Planned Features** (for future implementation):
- Browse products and view details.
- **Multi-language support**: customers can switch language (English, French, Chinese). All product names, descriptions, category names, and UI labels are displayed in selected language (translated content from backend API).
- **Cart Management**: Add items to cart (frontend-only state). Cart is maintained in browser session/memory. When customer is ready, cart items are submitted as a single order via `POST /api/v1/orders` endpoint. No separate backend cart persistence is required for Standard version.
- Place an order and receive confirmation.
- View order status (basic tracking).
- **In-store self-ordering (3 types)**:
  - **Dine-in (table-based)**: customer can scan a QR/barcode at a table *or* manually enter a table number to open the customer portal linked to the store and table, then place a **dine-in** order. **Note**: Tables must be defined/created by admin in the system before customers can use them.
  - **Takeout / online-ready (email-based)**: customer can enter an email address to identify the order context for **takeout** (and to support expanding to online ordering later).
  - **Walk-in / Counter purchase (no table, no email)**: customer can place an order in-store without selecting a table or providing email. This is for walk-in customers who order at the counter and wait for pickup. The order is linked only to the store (no table_id, no customer_email required).

**Note**: Backend APIs and database schema already support customer ordering functionality. Customer Portal frontend will be implemented in a future phase.

#### 4.3 Cashier Portal (Standard)
Focus: in-store cashier flow (like a supermarket cashier).
- Create orders on behalf of walk-in customers.
- Search/select products and build an order.
- **Multi-language support**: cashiers can switch language (English, French, Chinese). Product names, categories, and UI labels displayed in selected language (translated content from backend API).
- Submit order to backend for fulfillment.
- Process payments and generate receipts for customers (HTML display and PDF printing).
- **Refunds and voids**: process refunds and void payments for orders. **Permissions**: Only Admin and Cashier roles can process refunds/voids. **Workflow**: Refunds can be full or partial, must record reason, and update order/payment status accordingly.

#### 4.4 Inventory / Process Portal (Standard)
Focus: back-of-store fulfillment workflow.
- View incoming orders to prepare.
- **Multi-language support**: inventory staff can switch language (English, French, Chinese). Product names and UI labels displayed in selected language (translated content from backend API).
- **Item-level status tracking**: Track preparation status for each item (pending → start_making → item_done → ready_for_pickup).
- Manage preparation steps for each item.
- Mark items as prepared and ready for pickup.
- When all items are ready, order status automatically changes to **"Pending for Bill"** (visible to cashier for payment processing).

### 5) Pro Version (Future Scope)
The Pro edition will extend Standard with (non-exhaustive):
- **Payments**: online/in-store payment capture and reconciliation.
- **Customize products**: configurable options/add-ons (e.g., size, modifiers).
- **Members**: membership accounts, loyalty, member pricing/promotions.
- Additional reporting and operational features as needed.

### 6) Architecture & Technology Constraints
- **Frontend**: React
  - Separate frontends/areas for Admin, Customer, Cashier, Inventory (implementation may be multi-app or single app with role-based routing; decision TBD).
  - **Responsive Design**: All frontend portals must implement responsive design using modern CSS techniques (CSS Grid, Flexbox, media queries) to support desktop, tablet, and mobile devices.
- **Backend services**: Python (API-first)
- **Database**: must support **MySQL or Microsoft SQL Server (MSSQL)**.
  - Data model and queries should be designed to remain compatible with both (avoid vendor-specific SQL unless abstracted).
  - **Initial Database Configuration (Development)**:
    - **Server**: `localhost:1433` (MSSQL)
    - **Database Name**: `MiniStore`
    - **Username**: `sa`
    - **Password**: `Admin123`
    - **Note**: These credentials are for development environment only. Production credentials should be managed via secure configuration management.

### 6.1) Repository / Code Organization Rule
All implementation code must be stored under the top-level `src/` folder, separated by “solution” (portal/app) and backend services. This keeps requirements/docs and code cleanly separated.

Suggested structure (adjustable later):
- `src/frontend/`
  - `src/frontend/admin/` (Admin Portal)
  - `src/frontend/customer/` (Customer Order Portal)
  - `src/frontend/cashier/` (Cashier Portal)
  - `src/frontend/inventory/` (Inventory/Process Portal)
- `src/backend/`
  - `src/backend/api/` (Python API service)
  - `src/backend/domain/` (shared business logic, models)
  - `src/backend/db/` (DB adapters/migrations; supports MySQL and MSSQL)
  - `src/backend/tests/` (separate test project; API tests, unit tests, integration tests)

### 7) Cross-Cutting Requirements (Applies to all portals)
- **Authentication & authorization**: role-based access (roles TBD; at minimum: Admin, Cashier, Inventory Staff).
- **Multi-language support**: all portals support language switching (English, French, Chinese). Translations are managed by admin and served by backend APIs. Default language is English.
- **Responsive design**: all portals must support responsive design and work across multiple device types:
  - **Desktop**: Full-featured experience (1920px, 1366px, 1280px and above)
  - **Tablet**: Optimized layout (768px - 1024px)
  - **Mobile**: Mobile-friendly interface (320px - 767px)
  - Layouts should adapt fluidly using CSS media queries and flexible grid systems
  - Touch-friendly interfaces for tablet and mobile devices
- **Auditability**: track key changes (product/discount/order status changes) (detail TBD).
- **Order lifecycle consistency**: single source of truth for order states shared across portals.
- **Usability**: fast workflows for cashier and inventory; minimal clicks for common tasks.

**Note**: Customer Order Portal (Phase 2) will also follow these cross-cutting requirements when implemented.

### 7.1) Small Business Essentials (Restaurant / Coffee Shop Friendly)
To fully support typical small businesses (especially restaurants/coffee shops), the following capabilities are usually needed. We should plan for them early even if some ship later.

- **Order types & timing**
  - **[Standard]** Order type: pickup / takeaway / dine-in (delivery optional)
  - **[Standard]** In-store self-ordering (3 types):
    - table-based (scan QR/barcode or enter table number) for dine-in (tables must be defined by admin)
    - email-based for takeout (online-ready expansion)
    - walk-in/counter purchase (no table, no email required) for immediate pickup orders
  - **[Standard]** Promised/ready time + basic status tracking
  - **[Standard]** Cancel/void rules and reason tracking (basic)
- **Menu-style items (common for coffee/restaurant)**
  - **[Standard]** Simple modifiers/options (e.g., size, milk type) and item notes, **product images** (upload and display for customer ordering)
  - **[Pro/Future]** Advanced customization (complex rules, bundles, upsells)
- **Payments (practical minimum vs full processing)**
  - **[Standard]** Record payment status (paid/unpaid), tender type (cash/card), **receipt generation** (HTML/PDF), **refunds and voids** (full/partial refunds with reason tracking)
  - **[Pro/Future]** Payment processing integrations, online payments, refunds/chargebacks automation
- **Taxes & fees**
  - **[Standard]** Configurable tax rate(s) and correct tax/discount calculation
  - **[Pro/Future]** Multi-tax rules, jurisdiction-based rules, advanced rounding
- **Kitchen / preparation workflow**
  - **[Standard]** Route items to prep areas (e.g., kitchen vs bar) and show prep queue
  - **[Pro/Future]** Ticket printing / KDS integration (if needed)
- **Daily operations**
  - **[Standard]** Basic day-end / order summary report, **store hours configuration and validation** (prevent orders outside operating hours)
  - **[Pro/Future]** Cash drawer shifts (open/close, float, payouts), advanced audits
- **Inventory depth**
  - **[Standard]** Product availability and simple stock (if applicable)
  - **[Pro/Future]** Ingredient-level inventory, waste/spoilage, purchasing/receiving

### 8) Out of Scope (for now; may change later)
- Full Pro features (payments, membership, advanced customization) are **not** part of Standard Phase 1 unless explicitly added later.
- Exact UI/UX designs, detailed workflows, and detailed reporting formats will be defined in subsystem requirement docs.

### 9) Subsystem Requirement Documents
This main document is the scope guide. Detailed requirements for each subsystem will live in separate files (names can be adjusted later):
- `doc/requirement.admin.md` ✓ (Complete)
- `doc/requirement.cashier.md` ✓ (Complete)
- `doc/requirement.inventory.md` ✓ (Complete)
- `doc/requirement.backend.md` ✓ (Complete - API, data model, integrations, deployment)
- `doc/requirement.api.summary.md` ✓ (Complete - API endpoints summary)
- `doc/requirement.customer.md` (Future - Customer Order Portal deferred to future phase)

### 10) Open Questions (to resolve during detailed specs)
- Roles/permissions model (which actions each role can perform).
- Order lifecycle states and transitions (e.g., New → Preparing → Ready → Completed/Cancelled).
- Discount rules for Standard vs Pro.
- Reporting scope (standard reports list, export formats).
- Whether portals are separate apps or a unified app with role-based modules.


