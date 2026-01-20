# MiniStore — Cashier Portal Development Guide

## Table of Contents

1. [Analysis Summary](#1-analysis-summary)
2. [Current Solution Overview](#2-current-solution-overview)
3. [Daily Cashier Workflow & Functions](#3-daily-cashier-workflow--functions)
4. [Design Principles: Clean & Clear Dashboard](#4-design-principles-clean--clear-dashboard)
5. [Reference: Modern Cashier Platform Practices](#5-reference-modern-cashier-platform-practices)
6. [Technical Implementation Guide](#6-technical-implementation-guide)
7. [API Map for Cashier](#7-api-map-for-cashier)
8. [Suggested Screen Structure](#8-suggested-screen-structure)
9. [Open Items & Conventions](#9-open-items--conventions)

---

## 1. Analysis Summary

### 1.1 Documentation

| Document | Relevance to Cashier |
|----------|----------------------|
| `requirement.cashier.md` | **Primary spec**: auth, order creation, product search, payment, receipts, refunds/voids, order lookup, discounts, store hours (cashier sends `ignore_store_hours: true`), multi-language, UI/UX. |
| `requirement.main.md` | System overview, Cashier as one of three Phase 1 portals (with Admin, Inventory). |
| `requirement.api.summary.md` | Full API list; cashier uses auth, products, categories, orders, order-items, payments, receipts, discounts, stores (is-open, ui-labels, languages). |
| `requirement.backend.md` | Data model (orders, order_items, payments, products, etc.), order lifecycle, tax/discount rules. |
| `requirement.scenarios.md` | Cashier flow (sequence, order modification, payment/refund, receipt), role matrix. |

### 1.2 Codebase

- **Backend (Python/FastAPI)**: Implemented. Cashier-relevant routes exist: `auth`, `orders`, `order_items`, `payments`, `receipts`, `products`, `categories`, `discounts`, `stores`, `ui_labels`, `tables` (for dine-in), `files`. Authorization uses `require_cashier_or_admin` (Admin, Cashier, InventoryStaff) on payments; requirements specify Admin/Cashier for refunds/voids—align as needed.
- **Admin Portal (React/Vite)**: Reference for structure (components, pages, services, context, hooks, `api.js` with JWT), routing, `orderService`, `getReceipt`, etc.
- **Cashier frontend**: **Not yet implemented.** This guide targets building `src/cashier/` from scratch.

### 1.3 Gaps to Implement

- New React app under `src/cashier/` (or `src/frontend/cashier/` per `requirement.main.md`).
- Cashier-specific flows: **Point-of-Sale (POS)** order creation, **Ready-for-Payment** queue, **Payment & Receipt**, **Refund/Void**, **Order Lookup**.
- UI tuned for **speed, clarity, and daily workflow** (not admin-style deep configuration).

---

## 2. Current Solution Overview

### 2.1 System Context

```
[Cashier Portal - TO BUILD]  ----REST---->  [Backend API - EXISTS]
                                                     |
                                              [MSSQL - EXISTS]
```

- **Backend base URL**: `http://localhost:8000` (dev). API prefix: `/api/v1`.
- **Auth**: JWT (`/auth/login`, `/auth/refresh`, `/auth/me`, `/auth/roles`). Store `access_token` and optionally `refresh_token`; send `Authorization: Bearer <token>`.

### 2.2 Order Lifecycle (Cashier View)

| Status | Meaning for Cashier |
|--------|---------------------|
| **New** | Order just created; kitchen/inventory will pick up. |
| **Preparing** | Being prepared; cashier can still add items. |
| **Pending for Bill** | **All items ready**; primary state for **payment**. |
| **Paid** | Payment done; can print receipt, handle refunds later. |
| **Completed** | Picked up / closed. |
| **Cancelled** | No payment. |

Modify (add/remove items): allowed for **New**, **Preparing**, **Pending for Bill**.  
Adding items to **Pending for Bill** auto-reverts order to **Preparing**.

### 2.3 Roles & Permissions

- **Cashier**: Create orders, process payments, receipts, refunds/voids, order lookup, apply discounts, store-hours override.
- **Admin**: Same as Cashier plus full system config (handled in Admin portal).
- **InventoryStaff**: Prep workflow; some read-only overlap with orders. Cashier UI should focus on cashier tasks.

---

## 3. Daily Cashier Workflow & Functions

Prioritize these **daily** activities. The dashboard and navigation should center on them.

### 3.1 Start of Shift

1. **Login** (email/username + password) → JWT.
2. **Optional**: Store open/closed status (`GET /stores/{id}/is-open`). Cashier sends `ignore_store_hours: true` when creating orders so store hours do not block.
3. **Language**: Load `language` from localStorage; pass to products, categories, ui-labels, receipts.

### 3.2 Core Workflow: Create Order → Pay → Receipt

| Step | Action | Notes |
|------|--------|-------|
| 1 | **New sale** | Start blank order or “New order”. |
| 2 | **Add items** | Search/browse products (`GET /products`, `?search=`, `?category=`), add with qty and options. Optional: `POST /orders` with all items, or create order then `POST /orders/{id}/items` incrementally. |
| 3 | **Order type** | Walk-in (default), Dine-in (choose table), Takeaway (customer email). Set `table_id` / `customer_email` per `requirement.cashier.md`. |
| 4 | **Discount** | `GET /discounts`, apply via `POST /orders` or `POST /discounts/{id}/apply` as per API design. Validate at submit. |
| 5 | **Submit order** | `POST /orders` (or finalize items). Cashier sends `ignore_store_hours: true` so store hours do not block. |
| 6 | **Wait for “Pending for Bill”** | Poll or refresh `GET /orders/{id}`; when status = **Pending for Bill**, enable **Pay** and **Receipt**. |
| 7 | **Payment** | `POST /orders/{id}/payments` (method: cash/card/other, amount). Supports partial. |
| 8 | **Receipt** | `GET /orders/{id}/receipt?format=text` or `?format=html`, optional `printer_width`, `language`. |

### 3.3 Secondary Workflows

- **Order lookup**: Search by order number, customer, date, status (`GET /orders` with filters). View details, then Pay / Receipt / Refund as allowed.
- **Refund**: `GET /orders/{id}/payments` → `POST /payments/{id}/refund` with `reason`, `amount` (partial) or full.
- **Void**: `POST /payments/{id}/void` with `reason`; only for unpaid.
- **Add items to existing order**: When status is New/Preparing/Pending for Bill: `POST /orders/{id}/items`. If was Pending for Bill, status goes back to Preparing.

### 3.4 Workflow Summary (for UI Design)

- **Primary path**: [ New order ] → [ Products + Cart ] → [ Submit ] → [ Wait: Pending for Bill ] → [ Pay ] → [ Receipt ].
- **Secondary**: [ Order lookup ] → [ Select ] → [ Pay / Receipt / Refund / Void ].
- **Tertiary**: [ Apply discount ], [ Language switch ].

---

## 4. Design Principles: Clean & Clear Dashboard

The cashier dashboard must be **clean, clear, and focused on daily workflow**. Avoid admin-style complexity.

### 4.1 Visual & Layout

- **Clarity over decoration**: Plenty of white space, clear typography, high contrast. Reserve strong color for states: success (e.g. Paid), warning (e.g. Pending), error (e.g. failed payment).
- **Task-oriented layout**: The most frequent action (e.g. “New order” or product grid) is the main focus. Summary metrics (today’s count, current order total) are secondary, not dominant.
- **Consistent navigation**: Sticky header/sidebar with few items. Examples: **Pos** (new order), **Pending Orders** (in-progress, status updates, Pay), **Orders** (lookup/ready-for-payment), **Settings** (language, logout). No deep hierarchies.

### 4.2 Information Hierarchy

- **Primary**: Current order (cart, total, submit, pay, receipt).
- **Secondary**: Ready-for-payment orders (Pending for Bill), order search.
- **Tertiary**: Language, user, store status, help.

### 4.3 Performance & Interaction

- **Fast**: Product search <500ms; order submit <1s. Debounce search; show loading skeletons for lists.
- **Immediate feedback**: Success/error toasts or inline messages for: order created, payment recorded, receipt generated, refund/void. Avoid subtle-only feedback.
- **Touch-friendly**: Min 44×44px tap targets for tablets/portables. Large “Pay” and “Receipt” buttons.

### 4.4 Content & Copy

- **Short labels**: “Pay”, “Receipt”, “New order”, “Refund”, “Order #”.
- **UI labels from backend**: Use `GET /stores/{id}/ui-labels?language=` for buttons, errors, and messages when available; fallback to default (e.g. English).

### 4.5 Responsiveness

- **Desktop (≥1280px)**: Full POS layout (e.g. product grid + cart + payment panel side-by-side).
- **Tablet (768–1024px)**: Touch-friendly, possibly stacked or tabbed (Products | Cart | Pay).
- **Mobile (320–767px)**: Single-column, big buttons; core flows only (simplified if needed).

---

## 5. Reference: Modern Cashier Platform Practices

Aligned with common POS/cashier UI practices (2024):

- **Daily workflow first**: Login → sales/returns → payments → end-of-shift. Dashboard highlights “what I need now”, not heavy analytics.
- **Minimal chrome**: Few nav items; avoid unnecessary widgets.
- **Payment flow**: Clear method buttons (Cash, Card, Other); optional split; minimal steps; obvious “Confirm” and “Receipt”.
- **Role-based**: Cashier sees only cashier screens; Admin uses Admin portal for config.
- **Feedback**: Clear success/error; optional subtle animation. No silent failures.
- **Accessibility**: Contrast, font size, keyboard/touch. Consider dark mode for long shifts (optional).
- **Session awareness**: Display current user and store; simple logout.

*Note: MiniStore Standard does not include cash-drawer shift open/close or full end-of-day reconciliation; those can be considered for a later phase. The “dashboard” here is the main POS + Order lookup, not a separate analytics home.*

---

## 6. Technical Implementation Guide

### 6.1 Suggested Repo Layout

If using `src/cashier/` (parallel to `src/admin/`):

```
src/cashier/
├── index.html
├── package.json
├── vite.config.js
├── .env
└── src/
    ├── main.jsx
    ├── App.jsx
    ├── components/       # reusable
    │   ├── common/       # Button, Input, Modal, Toast
    │   ├── layout/       # Header, Sidebar, PageContainer
    │   ├── pos/          # ProductGrid, Cart, PaymentPanel, ReceiptView
    │   └── orders/       # OrderCard, OrderSearch, OrderStatusBadge
    ├── pages/
    │   ├── Login.jsx
    │   ├── Pos.jsx           # Main POS: products + cart, submit (no payment)
    │   ├── PendingOrders.jsx # Pending orders: items, item/order status, Pay when Pending for Bill
    │   ├── Orders.jsx        # Order lookup + ready-for-payment list
    │   ├── OrderDetail.jsx   # Single order: Pay, Receipt, Refund, Void
    │   └── Settings.jsx      # Language, logout (minimal)
    ├── routes/
    │   ├── AppRoutes.jsx
    │   └── ProtectedRoute.jsx
    ├── services/
    │   ├── api.js        # axios, baseURL /api/v1, Bearer, 401→login
    │   ├── auth.js
    │   ├── products.js
    │   ├── categories.js
    │   ├── orders.js
    │   ├── payments.js
    │   ├── receipts.js
    │   ├── discounts.js
    │   └── stores.js     # is-open, ui-labels, languages
    ├── context/
    │   ├── AuthContext.js
    │   └── LanguageContext.js
    ├── hooks/
    │   ├── useAuth.js
    │   └── useLanguage.js
    ├── utils/
    │   ├── formatting.js # money, date
    │   └── validation.js
    └── styles/
        └── global.css
```

### 6.2 Stack (Match Admin for Consistency)

- **React 18**, **Vite**, **React Router 6**, **Axios**.
- **CSS**: Plain CSS or CSS modules; keep it simple. Optional: a minimal design tokens file (colors, spacing, font sizes) for “clean” look.

### 6.3 Environment

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_API_VERSION=v1
```

### 6.4 Auth & API Client

- Reuse patterns from Admin: `api.js` (axios, `Authorization: Bearer` from `localStorage`), 401 → clear tokens and redirect to `/login`. `AuthContext` for `user`, `login`, `logout`, `isAuthenticated`.
- Cashier login: `POST /auth/login`; optionally `GET /auth/me` and `GET /auth/roles` on app load to enforce Cashier (or Admin) and to get `store_id`.

### 6.5 Language

- `LanguageContext` + `useLanguage` with `language` in localStorage (`en`|`fr`|`zh`).
- Append `?language=` to: `GET /products`, `GET /categories`, `GET /stores/{id}/ui-labels`, `GET /orders/{id}/receipt`.

### 6.6 Order Creation: Single vs Incremental

- **Single**: `POST /orders` with `items[]`, `order_type`, `table_id`/`customer_email`, `discount_id`, `ignore_store_hours: true`. Easiest for "submit at once" UX.
- **Incremental**: `POST /orders` with minimal body, then `POST /orders/{id}/items` as the cashier adds. Better if you want to show order# and “add more” before submit.
- Choose one as default; the other can be an advanced option.

---

## 7. API Map for Cashier

All under `{base}/api/v1`. Auth: `Authorization: Bearer <access_token>`.

### 7.1 Auth

| Method | Endpoint | Use |
|--------|----------|-----|
| POST | `/auth/login` | Login |
| POST | `/auth/logout` | Logout |
| POST | `/auth/refresh` | Refresh token |
| GET | `/auth/me` | Current user |
| GET | `/auth/roles` | Roles (e.g. Cashier, Admin) |

### 7.2 Catalog

| Method | Endpoint | Use |
|--------|----------|-----|
| GET | `/products` | List; `?store_id=`, `?category=`, `?search=`, `?language=` |
| GET | `/products/{id}` | Detail, options; `?language=` |
| GET | `/categories` | List; `?store_id=`, `?active=`, `?language=` |

### 7.3 Orders

| Method | Endpoint | Use |
|--------|----------|-----|
| POST | `/orders` | Create; body: `store_id`, `order_type`, `items`, `table_id`? , `customer_email`?, `notes`?, `discount_id`?, `ignore_store_hours: true`. **Payment not required** at create. Cashier sends `ignore_store_hours: true` so store hours do not block. |
| GET | `/orders` | List; `?store_id=`, `?status=`, `?status_in=New,Preparing,Pending for Bill`, `?from=`, `?to=`, `?customer=`, `?include_items=true` |
| GET | `/orders/{id}` | Detail, items, status |
| PUT | `/orders/{id}` | Update notes, customer info |
| PUT | `/orders/{id}/status` | Update order status; body: `{ "status": "New"\|"Preparing"\|"Pending for Bill" }` |
| PUT | `/orders/{id}/items/{item_id}/status` | Update item status; body: `{ "status": "pending"\|"start_making"\|"item_done"\|"ready_for_pickup" }` |
| DELETE | `/orders/{id}` | Cancel |
| POST | `/orders/{id}/items` | Add items |
| GET | `/orders/{id}/items` | List items and item status |

### 7.4 Order Items

| Method | Endpoint | Use |
|--------|----------|-----|
| PUT | `/order-items/{id}` | Update qty, options, notes |
| DELETE | `/order-items/{id}` | Remove item |

### 7.5 Payments

| Method | Endpoint | Use |
|--------|----------|-----|
| POST | `/orders/{id}/payments` | Record payment; `method`, `amount`, `status`? |
| GET | `/orders/{id}/payments` | Payment history |
| GET | `/payments/{id}` | Payment detail |
| POST | `/payments/{id}/refund` | Refund; `reason`, `amount`? (partial) |
| POST | `/payments/{id}/void` | Void; `reason` |

### 7.6 Receipts

| Method | Endpoint | Use |
|--------|----------|-----|
| GET | `/orders/{id}/receipt` | `?format=text|html`, `?printer_width=58|80|112`, `?language=` |

### 7.7 Discounts & Store

| Method | Endpoint | Use |
|--------|----------|-----|
| GET | `/discounts` | List; `?store_id=`, `?active=` |
| GET | `/discounts/{id}` | Detail |
| GET | `/stores/{id}/is-open` | Store open/closed |
| GET | `/stores/{id}/ui-labels` | `?language=` |
| GET | `/stores/{id}/languages` | Supported languages |
| GET | `/stores/{id}/tables` | Tables for dine-in |

### 7.8 Tables (Dine-in)

| Method | Endpoint | Use |
|--------|----------|-----|
| GET | `/stores/{id}/tables` | List tables for order form |

---

## 8. Suggested Screen Structure

### 8.1 Screens and Purpose

| Route | Screen | Purpose |
|-------|--------|---------|
| `/login` | Login | Email + password, set tokens, then redirect to `/pos` or `/orders`. |
| `/pos` | **Pos** | **Main “dashboard”**: product search + grid, cart, order type (walk-in/dine-in/takeaway), discount, submit. When selected order is **Pending for Bill**: Pay panel and Receipt. Clean, focused. |
| `/pending-orders` | **Pending Orders** | In-progress orders (New, Preparing, Pending for Bill) with items. Per-item status (Placed order/Preparing/Ready for pickup/Done) and order status. **Pay** when Pending for Bill. |
| `/orders` | **Orders** | Order lookup (filters: status, date, customer/order#). List. Emphasize **Pending for Bill** (e.g. top or badge). Click → `/orders/:id`. |
| `/orders/:id` | **Order detail** | Full order + items + status. Buttons: **Pay** (if Pending for Bill), **Receipt**, **Refund**, **Void** (by payment), **Add items** (if allowed). |
| `/settings` | **Settings** | Language selector, user name, Logout. Optional: store open/closed display. |

### 8.2 Pos (Main) Layout Sketch

- **Top**: Store name, Order # (when exists), Language, User, [ New order ].
- **Left (~60%)**: Search, Category tabs, Product grid (image, name, price). Tap/click adds to cart. Optional: modifiers modal.
- **Right (~40%)**: Cart (lines, qty, price, remove, notes). Order type (walk-in / Dine-in [table] / Takeaway [email]). Discount selector. **Subtotal, tax, total.** [ Submit order ] (and [ Add items ] if incremental). When status = Pending for Bill: [ Pay ] (opens method + amount), [ Receipt ].
- **Bottom or floating**: Optional compact “Ready to pay” strip (count or list) linking to `/orders?status=Pending for Bill`.

### 8.3 Orders List

- Filters: Status (e.g. Pending for Bill, New, Preparing, Paid), date range, order#/customer search.
- Table/cards: Order #, time, status, total, short item summary. **Pending for Bill** visually highlighted.
- Row click → `/orders/:id`.

### 8.4 Order Detail

- Full order header (#, type, table/customer, status) and lines (product, options, qty, price).
- **Pay** (if Pending for Bill): method, amount, confirm.
- **Receipt**: format (text/html), optional printer width and language; show or print.
- **Refund**: choose payment, full/partial, reason.
- **Void**: choose unpaid payment, reason.

---

## 9. Open Items & Conventions

### 9.1 From Requirements

- Exact discount apply flow: `POST /orders` with `discount_id` vs `POST /discounts/{id}/apply` and request shape — confirm with `requirement.api.summary.md` and backend.
- Receipt: **print** (browser print, or pass-through to receipt printer) vs **preview/download** only — decide for Phase 1.
- Keyboard shortcuts (e.g. F2 New order, F4 Pay) — optional, document if added.

### 9.2 Conventions to Align With Admin

- `api.js`: baseURL `{VITE_API_BASE_URL}/api/{VITE_API_VERSION}`; Bearer from `localStorage`; 401 → `/login`.
- Response handling: `response.data` or `response` depending on axios interceptor (Admin returns `response.data` in interceptor).
- Error format: `error.response?.data?.error?.message` or `details`.

### 9.3 Backend Consistency

- `store_id`: Cashier gets it from `/auth/me` or first store in multi-store. Use it in orders, products, discounts, stores.
- Idempotency: if backend supports idempotency keys for `POST /orders` or `POST /payments`, use when implementing.

### 9.4 Reference Docs

- **Requirement**: `doc/requirement.cashier.md`
- **API**: `doc/requirement.api.summary.md`
- **Backend**: `doc/requirement.backend.md`, `src/backend/DEVELOPMENT.backend.md`
- **Scenarios**: `doc/requirement.scenarios.md`
- **Admin (structure)**: `src/admin/DEVELOPMENT.md`

---

## Summary

- **Scope**: Build Cashier portal (React/Vite) under `src/cashier/` using existing backend.
- **Focus**: **Daily workflow** — New order → Products + Cart → Submit → Pending for Bill → Pay → Receipt; plus Order lookup, Refund, Void.
- **UI**: **Clean, clear**, task-oriented; minimal chrome; strong feedback; touch-friendly; responsive.
- **APIs**: Auth, products, categories, orders, order-items, payments, receipts, discounts, stores (is-open, ui-labels, languages), tables.

This guide should be enough to start implementation and to keep the cashier dashboard aligned with both MiniStore requirements and current cashier platform practices.
