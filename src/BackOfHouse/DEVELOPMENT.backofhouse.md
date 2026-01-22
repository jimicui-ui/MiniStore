# MiniStore — Back of House Portal Development Guide

## Table of Contents

1. [Analysis Summary](#1-analysis-summary)
2. [Current Solution Overview](#2-current-solution-overview)
3. [Daily Back of House Workflow & Functions](#3-daily-back-of-house-workflow--functions)
4. [Design Principles: Kitchen Display System (KDS) Style](#4-design-principles-kitchen-display-system-kds-style)
5. [Reference: Modern Kitchen Display Practices](#5-reference-modern-kitchen-display-practices)
6. [Technical Implementation Guide](#6-technical-implementation-guide)
7. [API Map for Back of House](#7-api-map-for-back-of-house)
8. [Suggested Screen Structure](#8-suggested-screen-structure)
9. [Additional Implementation Details](#9-additional-implementation-details)
10. [Best Practices](#10-best-practices)
11. [Troubleshooting](#11-troubleshooting)
12. [Testing](#12-testing)
13. [Open Items & Conventions](#13-open-items--conventions)

---

## 1. Analysis Summary

### 1.1 Documentation

| Document | Relevance to Back of House |
|----------|---------------------------|
| `requirement.backofhouse.md` | **Primary spec**: auth, prep queue, order preparation workflow, item-level status tracking (pending → start_making → item_done → ready_for_pickup), order status auto-update (all items ready → "Pending for Bill"), fulfillment tasks, prep stations, multi-language, UI/UX. |
| `requirement.main.md` | System overview, BackOfHouse as one of three Phase 1 portals (with Admin, Cashier). |
| `requirement.api.summary.md` | Full API list; back of house uses auth, fulfillment, orders, order-items (status), stores (ui-labels, languages). |
| `requirement.backend.md` | Data model (orders, order_items with status, fulfillment_tasks, prep_station), order lifecycle, item status workflow. |
| `requirement.scenarios.md` | Back of house flow (prep queue, mark working, item status updates, completion), role matrix. |

### 1.2 Codebase

- **Backend (Python/FastAPI)**: Implemented. Back of house relevant routes exist: `auth`, `fulfillment` (queue, tasks, start, assign, ready, complete, cancel), `orders` (list, get, status), `order-items` (status update), `stores` (ui-labels, languages). Authorization uses `get_current_user` (BackOfHouseStaff, Admin, Cashier can access).
- **Admin Portal (React/Vite)**: Reference for structure (components, pages, services, context, hooks, `api.js` with JWT), routing, `orderService`, etc.
- **Cashier Portal (React/Vite)**: Reference for POS-style UI patterns, order display, status management.
- **Back of House frontend**: **Not yet implemented.** This guide targets building `src/backofhouse/` from scratch.

### 1.3 Gaps to Implement

- New React app under `src/backofhouse/` (or `src/frontend/backofhouse/` per `requirement.main.md`).
- Back of house specific flows: **Prep Queue** (pending orders), **Mark as Working** (auto-assign), **Item Status Updates** (start_making → item_done → ready_for_pickup), **Order Completion**, **Prep Station Filtering**.
- UI tuned for **kitchen/bar environment**: large text, clear status indicators, fast updates, touch-friendly for tablets.

---

## 2. Current Solution Overview

### 2.1 System Context

```
[Back of House Portal - TO BUILD]  ----REST---->  [Backend API - EXISTS]
                                                          |
                                                   [MSSQL - EXISTS]
```

- **Backend base URL**: `http://localhost:8000` (dev). API prefix: `/api/v1`.
- **Auth**: JWT (`/auth/login`, `/auth/refresh`, `/auth/me`, `/auth/roles`). Store `access_token` and optionally `refresh_token`; send `Authorization: Bearer <token>`.
- **Role**: BackOfHouseStaff (or Admin/Cashier for testing).

### 2.2 Order Lifecycle (Back of House View)

| Status | Meaning for Back of House |
|--------|--------------------------|
| **New** | Order just received; **ready to start preparing**. |
| **Preparing** | Order is being worked on (at least one item started). |
| **Pending for Bill** | **All items ready**; order ready for payment (cashier will handle). |
| **Paid** | Payment done; can mark as completed when customer picks up. |
| **Completed** | Customer picked up; order closed. |
| **Cancelled** | Order cancelled; no preparation needed. |

**Item Status Workflow**:
- `pending` → `start_making` → `item_done` → `ready_for_pickup`
- When **ALL items** reach `ready_for_pickup`, order status **auto-updates** to "Pending for Bill".

### 2.3 Roles & Permissions

- **BackOfHouseStaff**: View prep queue, mark orders as working (auto-assign), update item status, complete orders, filter by prep station.
- **Admin**: Same as BackOfHouseStaff plus full system config (handled in Admin portal).
- **Cashier**: Can view orders but focuses on payment workflow (handled in Cashier portal).

---

## 3. Daily Back of House Workflow & Functions

Prioritize these **daily** activities. The dashboard and navigation should center on them.

### 3.1 Start of Shift

1. **Login** (email/username + password) → JWT.
2. **Load Prep Queue**: `GET /fulfillment/queue` (default: status="preparing" or show "New" orders).
3. **Language**: Load `language` from localStorage; pass to products, categories, ui-labels.

### 3.2 Core Workflow: View Queue → Start Preparing → Update Items → Mark Ready

| Step | Action | Notes |
|------|--------|-------|
| 1 | **View Prep Queue** | See orders in "New" status (pending) or "Preparing" (assigned). |
| 2 | **Mark Order as "Working"** | `POST /orders/{id}/fulfillment/start` → order status → "Preparing", auto-assigned to current user. |
| 3 | **View Order Details** | `GET /orders/{id}` → see items, quantities, modifiers, prep station. |
| 4 | **Update Item Status** | For each item: `PUT /order-items/{item_id}/status` → `start_making` → `item_done` → `ready_for_pickup`. |
| 5 | **Auto-Update to "Pending for Bill"** | When ALL items are `ready_for_pickup`, order status auto-updates (backend handles). |
| 6 | **Complete Order** | After payment, when customer picks up: `PUT /fulfillment/tasks/{task_id}/complete` (if order is "Paid"). |

### 3.3 Secondary Workflows

- **Filter by Prep Station**: Filter queue by prep station (kitchen, bar, etc.) via `GET /fulfillment/queue?prep_station=kitchen`.
- **Filter by Assigned User**: `GET /fulfillment/queue?assigned_to_user_id={id}` or show "My Orders" (current user).
- **Filter by Status**: Show "New", "Preparing", "Pending for Bill" separately.
- **Reassign Order**: `PUT /fulfillment/tasks/{task_id}/assign` (optional, if needed).

### 3.4 Workflow Summary (for UI Design)

- **Primary path**: [ View Orders (New/Preparing) ] → [ See All Items in Each Order ] → [ Mark Working (if New) ] → [ Update Each Item Status Inline ] → [ All Items Ready → Auto "Pending for Bill" ] → [ Complete when Paid ].
- **Key Design**: Each order displayed as a card (like cashier's pending orders) showing all items with status dropdowns/buttons. BOH staff can work on items directly without navigating to a detail page.
- **Secondary**: [ Filter by Station/User/Status ], [ Language switch ], [ My Orders (assigned to me) ].

---

## 4. Design Principles: Kitchen Display System (KDS) Style

The back of house dashboard must be **optimized for kitchen/bar environments**: large text, clear status indicators, fast updates, touch-friendly.

### 4.1 Visual & Layout

- **Large, Clear Text**: High contrast, large fonts (minimum 16px, preferably 18-20px for order numbers and item names). Kitchen environments need readability from a distance.
- **Status Color Coding**: 
  - **New** (pending): Yellow/Orange
  - **Preparing** (working): Blue
  - **Ready** (ready_for_pickup): Green
  - **Completed**: Gray
- **Grid/Tile Layout**: Display multiple orders as tiles/cards in a grid. Each order card shows: order number, time, table (if dine-in), items with status, assigned user.
- **Item-Level Status**: Each item in an order shows its status with visual indicators (badges, progress bars, or color coding).
- **Minimal Navigation**: Sticky header with: **Queue** (main view), **My Orders** (filtered), **Settings** (language, logout). No deep hierarchies.

### 4.2 Information Hierarchy

- **Primary**: Prep queue (orders to prepare), current order details (when selected), item status buttons.
- **Secondary**: Order filters (status, station, user), order notes/special instructions.
- **Tertiary**: Language, user, store status, help.

### 4.3 Performance & Interaction

- **Fast**: Queue refresh <500ms; status update <300ms. Use polling (every 5-10 seconds) or WebSocket for real-time updates.
- **Immediate Feedback**: Success/error toasts or inline messages for: order marked working, item status updated, order ready.
- **Touch-Friendly**: Min 44×44px tap targets for tablets. Large "Mark Working", "Start Making", "Done", "Ready" buttons.
- **Auto-Refresh**: Queue auto-refreshes periodically (configurable, default 10 seconds) to show new orders.

### 4.4 Content & Copy

- **Short Labels**: "Working", "Start", "Done", "Ready", "Order #", "Table", "Items".
- **UI Labels from Backend**: Use `GET /stores/{id}/ui-labels?language=` for buttons, errors, and messages when available; fallback to default (e.g. English).

### 4.5 Responsiveness

- **Desktop (≥1280px)**: Multi-column grid of order cards, detailed item view side-by-side.
- **Tablet (768–1024px)**: Touch-friendly, single or two-column grid, large buttons. **Primary target** for kitchen/bar tablet mounts.
- **Mobile (320–767px)**: Single-column, big buttons; core flows only (simplified if needed).

---

## 5. Reference: Modern Kitchen Display Practices

Aligned with common Kitchen Display System (KDS) practices (2024):

- **Order-First Layout**: Orders are the primary focus, not deep navigation. Orders appear as soon as they're created.
- **Status-Driven Workflow**: Clear visual status for each order and item. Staff can quickly see what needs attention.
- **Minimal Clicks**: One tap to mark working, one tap to update item status. Avoid multi-step dialogs for common actions.
- **Real-Time Updates**: Queue updates automatically as orders come in and status changes. No manual refresh needed.
- **Prep Station Awareness**: Filter by station (kitchen, bar) to show only relevant orders.
- **Item-Level Tracking**: Track each item separately (not just order-level). Some items may be ready before others.
- **Accessibility**: High contrast, large text, clear visual indicators. Consider dark mode for long shifts (optional).
- **Session Awareness**: Display current user and store; simple logout.

*Note: MiniStore Standard focuses on order fulfillment workflow. Advanced features like order timers, priority queues, and sound alerts can be considered for a later phase.*

---

## 6. Technical Implementation Guide

### 6.0 Prerequisites

#### Required Software
- **Node.js**: Version 18.x or higher (LTS version recommended)
- **Package Manager**: `npm` (comes with Node.js) or `yarn` or `pnpm`
- **Git**: For version control

#### Development Tools (Recommended)
- **Code Editor**: VS Code, WebStorm, or any preferred IDE
- **Browser DevTools**: Chrome DevTools or Firefox DevTools
- **API Testing**: Postman, Insomnia, or use FastAPI's Swagger UI (`http://localhost:8000/docs`)

#### Backend Requirements
- **Backend API**: Must be running (see `src/backend/DEVELOPMENT.backend.md`)
- **Database**: Microsoft SQL Server must be running and accessible
- **API Base URL**: `http://localhost:8000` (default)

### 6.1 Initial Setup

#### 1. Navigate to Back of House Folder
```bash
cd src/backofhouse
```

#### 2. Initialize React Project (if not exists)
```bash
# Using Vite (recommended, matches Admin/Cashier)
npm create vite@latest . -- --template react

# Or using Create React App
npx create-react-app .
```

#### 3. Install Dependencies
```bash
# Using npm
npm install

# Or using yarn
yarn install

# Or using pnpm
pnpm install

# Install required packages
npm install axios react-router-dom
```

#### 4. Configure Environment Variables

Create a `.env` file in `src/backofhouse/`:

```env
# API Configuration
VITE_API_BASE_URL=http://localhost:8000
VITE_API_VERSION=v1

# Environment
VITE_ENVIRONMENT=development
```

#### 5. Start Development Server
```bash
# Using npm
npm run dev

# Or using yarn
yarn dev

# Or using pnpm
pnpm dev
```

The back of house portal will be available at: `http://localhost:5173` (Vite default) or `http://localhost:3000` (CRA)

#### 6. Verify Backend Connection

Ensure the backend API is running:
- Backend URL: `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health` (if available)

### 6.1 Suggested Repo Layout

If using `src/backofhouse/` (parallel to `src/admin/` and `src/cashier/`):

```
src/backofhouse/
├── index.html
├── package.json
├── vite.config.js
├── .env
└── src/
    ├── main.jsx
    ├── App.jsx
    ├── components/       # reusable
    │   ├── common/       # Button, Input, Modal, Toast, StatusBadge
    │   ├── layout/       # Header, Sidebar, PageContainer
    │   ├── queue/        # PrepQueue, OrderCard (shows order header + all items with status controls), OrderTile
    │   ├── orders/       # OrderDetail, OrderItemsList, ItemStatusButton (for inline item status updates)
    │   └── filters/      # QueueFilters, StationFilter, StatusFilter (New/Preparing)
    ├── pages/
    │   ├── Login.jsx
    │   ├── PrepQueue.jsx      # Main queue view: grid of orders
    │   ├── OrderDetail.jsx    # Single order: items, status updates
    │   ├── MyOrders.jsx       # Filtered view: orders assigned to me
    │   └── Settings.jsx       # Language, logout (minimal)
    ├── routes/
    │   ├── AppRoutes.jsx
    │   └── ProtectedRoute.jsx
    ├── services/
    │   ├── api.js        # axios, baseURL /api/v1, Bearer, 401→login
    │   ├── auth.js
    │   ├── fulfillment.js
    │   ├── orders.js
    │   ├── orderItems.js
    │   └── stores.js     # ui-labels, languages
    ├── context/
    │   ├── AuthContext.js
    │   └── LanguageContext.js
    ├── hooks/
    │   ├── useAuth.js
    │   ├── useLanguage.js
    │   └── usePrepQueue.js  # Custom hook for queue polling
    ├── utils/
    │   ├── formatting.js # time, date
    │   └── validation.js
    └── styles/
        └── global.css
```

### 6.2 Stack (Match Admin/Cashier for Consistency)

- **React 18**, **Vite**, **React Router 6**, **Axios**.
- **CSS**: Plain CSS or CSS modules; keep it simple. Use design tokens for colors (status colors), spacing, font sizes for "kitchen-friendly" look.

### 6.3 Environment

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_API_VERSION=v1
```

### 6.4 Auth & API Client

- Reuse patterns from Admin/Cashier: `api.js` (axios, `Authorization: Bearer` from `localStorage`), 401 → clear tokens and redirect to `/login`. `AuthContext` for `user`, `login`, `logout`, `isAuthenticated`.
- Back of house login: `POST /auth/login`; optionally `GET /auth/me` and `GET /auth/roles` on app load to enforce BackOfHouseStaff (or Admin) and to get `store_id`.

### 6.5 Language

- `LanguageContext` + `useLanguage` with `language` in localStorage (`en`|`fr`|`zh`).
- Append `?language=` to: `GET /products`, `GET /categories`, `GET /stores/{id}/ui-labels`, `GET /orders/{id}`.

### 6.6 Queue Polling / Real-Time Updates

- **API Endpoint**: Use `GET /orders?store_id={id}&status_in=New,Preparing&include_items=true` to get orders with all items (similar to cashier's pending orders).
- **Polling**: Use `setInterval` or `useEffect` with polling (every 10 seconds) to refresh queue.
- **Custom Hook**: `usePrepQueue` hook that manages polling, filters, and state.
- **WebSocket** (optional, future): Consider WebSocket for real-time updates if needed.

### 6.7 Development Workflow

#### 1. Create a Feature Branch
```bash
git checkout -b feature/your-feature-name
```

#### 2. Implement Feature
- Follow code organization guidelines
- Create components in appropriate folders
- Add API service methods for backend calls
- Implement proper error handling
- Add loading states and user feedback

#### 3. Test Feature
- Test in browser (manual testing)
- Verify API integration
- Test responsive design (desktop, tablet, mobile)
- Test multi-language support
- Test item status workflow

#### 4. Commit Changes
```bash
git add .
git commit -m "feat: add prep queue with item status updates"
```

#### 5. Push and Create Pull Request
```bash
git push origin feature/your-feature-name
```

### 6.8 Service Layer Examples

#### API Client Setup (`src/services/api.js`)

```javascript
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const API_VERSION = import.meta.env.VITE_API_VERSION || 'v1';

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
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default apiClient;
```

#### Orders Service (`src/services/orders.js`)

```javascript
import apiClient from './api';

export const orderService = {
  // List orders for prep queue
  listPrepQueue: async (params) => {
    const response = await apiClient.get('/orders', { params });
    return response;
  },

  // Get order details
  getOrder: async (orderId, language) => {
    const params = language ? { language } : {};
    const response = await apiClient.get(`/orders/${orderId}`, { params });
    return response.data;
  },

  // Update order status
  updateOrderStatus: async (orderId, status) => {
    const response = await apiClient.put(`/orders/${orderId}/status`, { status });
    return response.data;
  },

  // Get order status history
  getStatusHistory: async (orderId) => {
    const response = await apiClient.get(`/orders/${orderId}/status`);
    return response.data;
  },
};
```

#### Fulfillment Service (`src/services/fulfillment.js`)

```javascript
import apiClient from './api';

export const fulfillmentService = {
  // Start fulfillment (mark as working)
  startFulfillment: async (orderId) => {
    const response = await apiClient.post(`/orders/${orderId}/fulfillment/start`);
    return response.data;
  },

  // Get prep queue
  getQueue: async (params) => {
    const response = await apiClient.get('/fulfillment/queue', { params });
    return response;
  },

  // Complete fulfillment task
  completeTask: async (taskId) => {
    const response = await apiClient.put(`/fulfillment/tasks/${taskId}/complete`);
    return response.data;
  },
};
```

#### Order Items Service (`src/services/orderItems.js`)

```javascript
import apiClient from './api';

export const orderItemService = {
  // Update item status
  updateItemStatus: async (itemId, status) => {
    const response = await apiClient.put(`/order-items/${itemId}/status`, { status });
    return response.data;
  },

  // Get order items
  getOrderItems: async (orderId) => {
    const response = await apiClient.get(`/orders/${orderId}/items`);
    return response.data;
  },
};
```

### 6.9 Component Examples

#### Order Card Component (`src/components/queue/OrderCard.jsx`)

```javascript
import React from 'react';
import { orderItemService } from '../../services/orderItems';
import { useToast } from '../../context/ToastContext';
import './OrderCard.css';

const ITEM_STATUS_OPTIONS = [
  { value: 'pending', label: 'Pending' },
  { value: 'start_making', label: 'Start Making' },
  { value: 'item_done', label: 'Done' },
  { value: 'ready_for_pickup', label: 'Ready' },
];

const OrderCard = ({ order, onUpdate }) => {
  const { showSuccess, showError } = useToast();
  const [updating, setUpdating] = React.useState(null);

  const handleItemStatusChange = async (itemId, newStatus) => {
    setUpdating(itemId);
    try {
      await orderItemService.updateItemStatus(itemId, newStatus);
      showSuccess('Item status updated');
      onUpdate?.();
    } catch (error) {
      showError(error.response?.data?.error?.message || 'Failed to update item status');
    } finally {
      setUpdating(null);
    }
  };

  return (
    <div className="order-card">
      <div className="order-card-header">
        <h3>Order #{order.order_number || order.id}</h3>
        <span className="order-time">{new Date(order.created_at).toLocaleTimeString()}</span>
        {order.table_id && <span className="order-table">Table {order.table_id}</span>}
        <span className={`order-status-badge status-${order.status.toLowerCase()}`}>
          {order.status}
        </span>
      </div>

      {order.notes && (
        <div className="order-notes">
          <strong>Notes:</strong> {order.notes}
        </div>
      )}

      {order.customer_name && (
        <div className="order-customer">
          Customer: {order.customer_name}
          {order.customer_phone && ` • ${order.customer_phone}`}
        </div>
      )}

      <ul className="order-items-list">
        {(order.items || []).map((item) => (
          <li key={item.id} className="order-item">
            <div className="item-info">
              <span className="item-name">{item.product_name_snapshot} × {item.quantity}</span>
              {item.notes && <span className="item-note">({item.notes})</span>}
              {item.prep_station && <span className="item-station">[{item.prep_station}]</span>}
            </div>
            {item.options && item.options.length > 0 && (
              <div className="item-modifiers">
                {item.options.map((opt, idx) => (
                  <span key={idx}>{opt.option_name_snapshot}: {opt.value_name_snapshot}</span>
                )).join(', ')}
              </div>
            )}
            <select
              className="item-status-select"
              value={item.status || 'pending'}
              onChange={(e) => handleItemStatusChange(item.id, e.target.value)}
              disabled={updating === item.id}
            >
              {ITEM_STATUS_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default OrderCard;
```

---

## 7. API Map for Back of House

All under `{base}/api/v1`. Auth: `Authorization: Bearer <access_token>`.

### 7.1 Auth

| Method | Endpoint | Use |
|--------|----------|-----|
| POST | `/auth/login` | Login |
| POST | `/auth/logout` | Logout |
| POST | `/auth/refresh` | Refresh token |
| GET | `/auth/me` | Current user |
| GET | `/auth/roles` | Roles (e.g. BackOfHouseStaff, Admin) |

### 7.2 Fulfillment / Prep Queue

| Method | Endpoint | Use |
|--------|----------|-----|
| GET | `/fulfillment/queue` | Get prep queue; `?store_id=`, `?status=`, `?assigned_to_user_id=`, `?prep_station=` |
| GET | `/fulfillment/tasks` | List fulfillment tasks; `?store_id=`, `?status=`, `?assigned_to_user_id=` |
| GET | `/fulfillment/tasks/{task_id}` | Get fulfillment task details |
| GET | `/fulfillment/orders/{order_id}/task` | Get fulfillment task for a specific order |
| POST | `/orders/{order_id}/fulfillment/start` | Mark order as "working" (start preparing, auto-assign to current user, order status → Preparing) |
| PUT | `/fulfillment/tasks/{task_id}/assign` | Reassign task to different user (body: `{ "user_id": <user_id> }` or omit to assign to current user) |
| PUT | `/fulfillment/tasks/{task_id}/ready` | Mark order as ready for pickup (marks all items as ready_for_pickup) |
| PUT | `/fulfillment/tasks/{task_id}/complete` | Mark order as completed (when customer picks up, order must be "Paid") |
| PUT | `/fulfillment/tasks/{task_id}/cancel` | Cancel fulfillment task (if order is cancelled or cannot be fulfilled) |

### 7.3 Orders

| Method | Endpoint | Use |
|--------|----------|-----|
| GET | `/orders` | **Main endpoint for prep queue**: `?store_id={id}&status_in=New,Preparing&include_items=true` - Get orders with status "New" or "Preparing" with all items included (similar to cashier's pending orders). Additional filters: `?from=`, `?to=`, `?assigned_to_user_id=`, `?order_type=`, `?search=` |
| GET | `/orders/{id}` | Detail, items, status, customer info, table (for optional detail page) |
| PUT | `/orders/{id}/status` | Update order status (optional, usually auto-updated) |
| GET | `/orders/{id}/status` | Get order status history (list of status changes with timestamps) |

### 7.4 Order Items (Status Updates)

| Method | Endpoint | Use |
|--------|----------|-----|
| GET | `/orders/{id}/items` | List items with statuses |
| PUT | `/order-items/{item_id}/status` | Update item status; body: `{ "status": "pending"\|"start_making"\|"item_done"\|"ready_for_pickup" }` |

### 7.5 Products & Categories (For Display)

| Method | Endpoint | Use |
|--------|----------|-----|
| GET | `/products` | List; `?store_id=`, `?category=`, `?language=` (for translated names) |
| GET | `/products/{id}` | Detail, options; `?language=` |
| GET | `/categories` | List; `?store_id=`, `?active=`, `?language=` |

### 7.6 Store

| Method | Endpoint | Use |
|--------|----------|-----|
| GET | `/stores/{id}/ui-labels` | `?language=` |
| GET | `/stores/{id}/languages` | Supported languages |

---

## 8. Suggested Screen Structure

### 8.1 Screens and Purpose

| Route | Screen | Purpose |
|-------|--------|---------|
| `/login` | Login | Email + password, set tokens, then redirect to `/queue`. |
| `/queue` | **Prep Queue** | **Main "dashboard"**: grid of order cards showing orders with status **"New"** or **"Preparing"** (similar to cashier's pending orders page). Each card shows: order #, time, table (if dine-in), **all items with status dropdowns/buttons**, assigned user. BOH staff can update item status directly from the card. Filters: status (New/Preparing), station, assigned user. Auto-refresh. |
| `/orders/:id` | **Order Detail** | Full order view (optional detail page): header (#, type, table/customer, status), items list (each with status buttons: Start Making, Done, Ready). Buttons: Mark Working (if New), Complete (if Paid). Most work can be done from `/queue` card view. |
| `/my-orders` | **My Orders** | Filtered queue: only orders assigned to current user (`?assigned_to_user_id={current_user.id}`). Same card-based layout as `/queue`. |
| `/settings` | **Settings** | Language selector, user name, Logout. Optional: auto-refresh interval, prep station filter default. |

### 8.2 Prep Queue (Main) Layout Sketch

- **Top**: Store name, Language, User, [ My Orders ], [ Settings ].
- **Filters Bar**: Status (New, Preparing, Pending for Bill), Prep Station (Kitchen, Bar, All), Assigned User (Me, All, Others).
- **Main Area**: Grid of order cards (responsive: 1-4 columns based on screen size). Each card:
  - **Header**: Order #, Time, Table (if dine-in), Status badge, Assigned user
  - **Items List**: Each item shows: Product name, Quantity, Modifiers (if any), Status badge (pending/start_making/item_done/ready_for_pickup)
  - **Actions**: [ Mark Working ] (if New), [ View Details ] → `/orders/:id`
- **Bottom or Floating**: Auto-refresh indicator (last updated time), manual refresh button.

### 8.3 Order Detail Layout

- **Header**: Order #, Type (Dine-in/Walk-in/Takeaway), Table (if dine-in), Customer (if available), Status, Assigned user, Created time.
- **Order Notes** (if exists): Display order-level notes prominently.
- **Customer Information** (if available): Name, phone, email.
- **Status History** (optional): Show order status change history with timestamps.
- **Items Section**: List of items, each with:
  - Product name, Quantity, Modifiers, Prep station
  - **Item Notes** (if exists): Special preparation instructions
  - **Status Buttons**: [ Start Making ] → [ Done ] → [ Ready ] (progressive, disable previous when next clicked)
  - Current status badge
- **Pricing Information** (for reference): Subtotal, discounts, tax, total.
- **Actions**: 
  - [ Mark Working ] (if order is New)
  - [ Complete Order ] (if order is Paid)
  - [ Back to Queue ]

### 8.4 Item Status Workflow UI

For each item, show status buttons that progress through:
1. **Pending** → [ Start Making ] → status: `start_making`
2. **Start Making** → [ Done ] → status: `item_done`
3. **Item Done** → [ Ready ] → status: `ready_for_pickup`
4. **Ready for Pickup** → (no button, show checkmark/badge)

When ALL items are `ready_for_pickup`, show notification: "All items ready! Order status: Pending for Bill" (auto-updated by backend).

---

## 9. Additional Implementation Details

### 9.1 Order Information Display

#### Order Notes
- Display order-level notes prominently in the order card (if `order.notes` exists)
- Show as a highlighted section or badge to draw attention to special instructions

#### Item Notes
- Display item-level notes (`item.notes`) next to each item
- Use subtle styling (italics, smaller font) to distinguish from main item name
- Important for special preparation instructions (e.g., "no onions", "extra spicy")

#### Customer Information
- Display customer name, phone, email (if available) in order card header
- Useful for takeaway orders or special requests
- Format: "Customer: John Doe • 555-1234"

#### Pricing Information (Reference Only)
- Display order totals (subtotal, discounts, tax, total) in order detail view
- Mark as "for reference only" - BOH doesn't need to act on pricing
- Useful for understanding order value or verifying discounts

### 9.2 Filtering & Sorting

#### Status Filtering
- Default: Show "New" and "Preparing" orders
- Optional: Add filter for "Pending for Bill" (to see ready orders)
- Use checkboxes or toggle buttons for quick filtering

#### Prep Station Filtering
- Get available stations from order items: `order.items.map(i => i.prep_station).filter(Boolean).unique()`
- Or maintain a list of known stations (kitchen, bar, etc.)
- Filter dropdown: "All Stations", "Kitchen", "Bar", etc.

#### Assigned User Filtering
- "All Orders" - show all orders
- "My Orders" - filter by `assigned_to_user_id === current_user.id`
- "Others' Orders" - filter by `assigned_to_user_id !== current_user.id && assigned_to_user_id !== null`

#### Date/Time Range Filtering
- Optional: Add date range picker for historical orders
- Default: Show current day's orders
- Use `?from={date}&to={date}` query parameters

#### Order Type Filtering
- Filter by: Walk-in, Dine-in, Takeaway
- Useful for organizing workflow by order type

#### Sorting
- **Default**: Sort by `created_at` (oldest first) - FIFO (First-In-First-Out)
- **By Table Number**: For dine-in orders, sort by table number (useful for grouping orders by table)
- **By Priority**: If priority field exists in order model, sort by priority (high to low) then time
- **By Status**: Group by status (New first, then Preparing) - useful for visual organization
- **By Assigned User**: Sort by assigned user name (useful for "My Orders" view)
- **UI**: Provide sorting dropdown or buttons in filters bar
- **Implementation**: Sort client-side after fetching orders, or use backend sorting if supported

### 9.3 Status History

- Display order status change history in order detail view
- Use `GET /orders/{id}/status` endpoint to get status history
- Show: Previous status → New status, timestamp, user (if available)
- Format: List or timeline view showing all status transitions
- Useful for tracking order progress and debugging
- Example implementation:
```javascript
const [statusHistory, setStatusHistory] = useState([]);

useEffect(() => {
  const loadHistory = async () => {
    try {
      const history = await orderService.getStatusHistory(orderId);
      setStatusHistory(history);
    } catch (error) {
      console.error('Failed to load status history', error);
    }
  };
  if (orderId) loadHistory();
}, [orderId]);
```

### 9.3.1 Item Timestamps Display

- Display item-level timestamps for tracking preparation progress:
  - `started_at`: When item preparation started
  - `completed_at`: When item preparation completed
  - `ready_at`: When item was marked ready for pickup
- Show timestamps in a subtle way (small text, tooltip, or expandable section)
- Useful for performance tracking and identifying bottlenecks
- Optional: Show elapsed time (e.g., "Started 5 minutes ago")

### 9.4 Confirmation Dialogs

For critical actions, show confirmation dialogs:
- **Mark Order as Working**: "Mark this order as working? It will be assigned to you."
- **Complete Order**: "Mark this order as completed? Customer has picked up."
- **Cancel Task**: "Cancel this fulfillment task? This action cannot be undone."
- **Reassign Order**: "Reassign this order to [User Name]? Current assignment will be removed."

### 9.4.1 Reassignment Functionality

- **UI**: Add "Reassign" button/option in order card or detail view
- **User Selection**: Show dropdown/list of available BackOfHouseStaff users
- **API Call**: `PUT /fulfillment/tasks/{task_id}/assign` with `{ "user_id": <user_id> }`
- **Confirmation**: Show confirmation dialog before reassigning
- **Visual Feedback**: Update order card to show new assigned user
- **Use Case**: When staff member needs to hand off order to another person

### 9.5 Toast/Notification System

Implement a toast notification system for user feedback:
- **Success**: Green toast for successful operations (item status updated, order marked working)
- **Error**: Red toast for errors (API failures, validation errors)
- **Info**: Blue toast for informational messages (order auto-updated to "Pending for Bill")
- **Warning**: Yellow toast for warnings (order already assigned to another user)

Example using context (similar to cashier):
```javascript
// src/context/ToastContext.jsx
import React, { createContext, useContext, useState } from 'react';

const ToastContext = createContext();

export const ToastProvider = ({ children }) => {
  const [toasts, setToasts] = useState([]);

  const showToast = (message, type = 'info') => {
    const id = Date.now();
    setToasts([...toasts, { id, message, type }]);
    setTimeout(() => {
      setToasts(toasts.filter(t => t.id !== id));
    }, 3000);
  };

  return (
    <ToastContext.Provider value={{ showToast, toasts }}>
      {children}
    </ToastContext.Provider>
  );
};

export const useToast = () => useContext(ToastContext);
```

### 9.6 Loading States

- Show loading spinner/skeleton while fetching orders
- Disable buttons/selects while updating item status
- Show "Updating..." text or spinner on the specific item being updated
- Use `updating` state to track which item/order is being updated

### 9.7 Empty States

- **No Orders**: Show friendly message: "No orders to prepare. New orders will appear here."
- **No Items**: Show message: "This order has no items."
- **Filtered Empty**: Show message: "No orders match your filters. Try adjusting your filters."

### 9.8 Error Handling

- **API Errors**: Display user-friendly error messages from `error.response?.data?.error?.message`
- **Network Errors**: Show "Connection error. Please check your internet connection."
- **401 Unauthorized**: Automatically redirect to login
- **404 Not Found**: Show "Order not found" message
- **500 Server Error**: Show "Server error. Please try again later."

### 9.9 Accessibility

- **Keyboard Navigation**: Ensure all interactive elements are keyboard accessible
- **ARIA Labels**: Add `aria-label` to status dropdowns and buttons
- **Screen Reader Support**: Use semantic HTML and proper heading hierarchy
- **Focus Indicators**: Clear focus indicators for keyboard navigation
- **Color Contrast**: Ensure sufficient contrast for status badges and text
- **Touch Targets**: Minimum 44×44px for touch devices

### 9.10 Dark Mode (Optional)

Consider implementing dark mode for long shifts:
- Store preference in localStorage
- Toggle in settings page
- Use CSS variables for colors to support theme switching
- Test contrast in both light and dark modes

---

## 10. Best Practices

### 10.1 Code Organization

- **Component Structure**: Keep components small and focused
- **Service Layer**: All API calls through service layer
- **Custom Hooks**: Extract reusable logic into custom hooks (`usePrepQueue`, `useOrderStatus`)
- **Context Providers**: Use context for global state (auth, language, toast)
- **Error Boundaries**: Implement error boundaries for error handling

### 10.2 State Management

- **Local State**: Use `useState` for component-specific state
- **Context**: Use context for global state (auth, language, toast)
- **Server State**: Consider using React Query or SWR for API data caching and polling
- **Form State**: Use form libraries (react-hook-form) for complex forms if needed

### 10.3 Performance

- **Code Splitting**: Use React.lazy() for route-based code splitting
- **Memoization**: Use `useMemo` and `useCallback` for expensive operations
- **Pagination**: Consider pagination for large order lists (if needed)
- **Debouncing**: Debounce search inputs and filters
- **Polling Optimization**: Only poll when page is visible (use `document.visibilityState`)

### 10.4 Security

- **Token Storage**: Store tokens securely (consider httpOnly cookies in production)
- **Input Validation**: Validate all user input (client-side and server-side)
- **XSS Protection**: Sanitize user input before display
- **HTTPS**: Always use HTTPS in production

### 10.5 Testing

- **Unit Testing**: Test components and services (Jest + React Testing Library)
- **Integration Testing**: Test API integration with mock data
- **Manual Testing**: Test all workflows (mark working, update item status, complete order)
- **Responsive Testing**: Test on desktop, tablet, mobile devices

---

## 11. Troubleshooting

### 11.1 Common Issues

#### API Connection Errors
**Problem**: Cannot connect to backend API

**Solutions**:
- Verify backend is running (`http://localhost:8000`)
- Check `VITE_API_BASE_URL` in `.env`
- Check CORS configuration in backend
- Check browser console for CORS errors

#### Authentication Issues
**Problem**: Token expired or invalid

**Solutions**:
- Check token expiration time
- Implement token refresh logic
- Clear localStorage and re-login
- Check token format in Authorization header

#### Item Status Not Updating
**Problem**: Item status update fails or doesn't reflect

**Solutions**:
- Check API endpoint: `PUT /order-items/{item_id}/status`
- Verify request body: `{ "status": "start_making" }`
- Check backend logs for errors
- Verify order status allows item updates (not "Paid" or "Completed")

#### Queue Not Refreshing
**Problem**: New orders don't appear automatically

**Solutions**:
- Check polling interval (should be 10 seconds)
- Verify API endpoint: `GET /orders?status_in=New,Preparing&include_items=true`
- Check if page is visible (pause polling when tab is hidden)
- Verify store_id is correct

#### Order Status Not Auto-Updating
**Problem**: Order doesn't change to "Pending for Bill" when all items ready

**Solutions**:
- Verify all items have status `ready_for_pickup`
- Check backend auto-update logic
- Refresh queue to see updated status
- Check backend logs for errors

---

## 12. Testing

### 12.1 Unit Testing

- **Framework**: Jest + React Testing Library
- **Test Files**: `*.test.js` or `*.spec.js` alongside components
- **Coverage**: Aim for >80% code coverage for critical components

Example test:
```javascript
// src/components/queue/OrderCard.test.jsx
import { render, screen, fireEvent } from '@testing-library/react';
import OrderCard from './OrderCard';

test('updates item status when dropdown changes', async () => {
  const order = {
    id: 1,
    order_number: '123',
    status: 'Preparing',
    items: [
      { id: 1, product_name_snapshot: 'Burger', quantity: 2, status: 'pending' }
    ]
  };
  
  const mockUpdate = jest.fn();
  render(<OrderCard order={order} onUpdate={mockUpdate} />);
  
  const statusSelect = screen.getByLabelText(/item status/i);
  fireEvent.change(statusSelect, { target: { value: 'start_making' } });
  
  // Verify API call was made
  expect(mockUpdate).toHaveBeenCalled();
});
```

### 12.2 Integration Testing

- **API Integration**: Test API service methods with mock data
- **Component Integration**: Test component interactions (mark working, update item status)
- **E2E Testing**: Consider Cypress or Playwright for E2E tests

### 12.3 Manual Testing Checklist

- [ ] Login with BackOfHouseStaff role
- [ ] View prep queue (New/Preparing orders)
- [ ] Mark order as "working" (auto-assigns to current user)
- [ ] Update item status: pending → start_making → item_done → ready_for_pickup
- [ ] Verify order auto-updates to "Pending for Bill" when all items ready
- [ ] Filter by prep station
- [ ] Filter by assigned user (My Orders)
- [ ] Filter by status (New/Preparing)
- [ ] Complete order (when Paid)
- [ ] Test responsive design (desktop, tablet, mobile)
- [ ] Test multi-language support (switch language)
- [ ] Test error handling (API errors, network errors)
- [ ] Test loading states
- [ ] Test empty states (no orders)
- [ ] Test order notes display
- [ ] Test item notes display
- [ ] Test product description display
- [ ] Test customer information display
- [ ] Test item timestamps display (if implemented)
- [ ] Test status history display
- [ ] Test reassignment functionality
- [ ] Test cancel fulfillment task
- [ ] Test auto-refresh functionality
- [ ] Test keyboard navigation
- [ ] Test touch interactions (tablet)
- [ ] Test sorting (by time, table, status)
- [ ] Test filtering combinations (status + station + user)
- [ ] Test status validation (prevent invalid transitions)
- [ ] Test error handling for business rule violations

---

## 13. Open Items & Conventions

### 13.1 From Requirements

- **Prep Station Configuration**: How are prep stations defined? Currently `order_items.prep_station` field exists, but station management (create/edit) may be admin-only. For now, filter by existing values.
- **Real-Time Updates**: Polling vs WebSocket — start with polling (10s interval), consider WebSocket later if needed.
- **Order Priority**: First-in-first-out (FIFO) vs priority-based — start with FIFO (order by `created_at`), add priority later if needed.
- **Sound/Visual Alerts**: Optional for new orders — consider adding later if needed.
- **Keyboard Shortcuts**: Optional (e.g. Space to mark working, Arrow keys to navigate) — document if added.
- **Product Description Display**: Requirements mention displaying product description. Include `product_description_snapshot` in item display if available.
- **Completion Reports**: Requirements mention viewing completed orders for reporting/analytics. This may be handled in Admin portal, but BOH could have a "Completed Orders" filter/view.
- **Batch Item Status Updates**: Requirements mention this as open question. For now, update items one at a time. Batch updates can be added later if needed.
- **Order Grouping by Table**: For dine-in orders, consider grouping orders by table number for easier coordination. This is mentioned in open questions.

### 9.2 Conventions to Align With Admin/Cashier

- `api.js`: baseURL `{VITE_API_BASE_URL}/api/{VITE_API_VERSION}`; Bearer from `localStorage`; 401 → `/login`.
- Response handling: `response.data` or `response` depending on axios interceptor (Admin/Cashier return `response.data` in interceptor).
- Error format: `error.response?.data?.error?.message` or `details`.

### 13.4 Backend Consistency

- `store_id`: Back of house gets it from `/auth/me` or first store in multi-store. Use it in fulfillment, orders, products.
- **Item Status Auto-Update**: Backend automatically updates order status to "Pending for Bill" when all items are `ready_for_pickup`. Frontend should poll or refresh to see the update.

### 13.5 Reference Docs

- **Requirement**: `doc/requirement.backofhouse.md`
- **API**: `doc/requirement.api.summary.md`
- **Backend**: `doc/requirement.backend.md`, `src/backend/DEVELOPMENT.backend.md`
- **Scenarios**: `doc/requirement.scenarios.md`
- **Admin (structure)**: `src/admin/DEVELOPMENT.md`
- **Cashier (structure)**: `src/cashier/DEVELOPMENT.cashier.md`

---

## Summary

- **Scope**: Build Back of House portal (React/Vite) under `src/backofhouse/` using existing backend.
- **Focus**: **Daily workflow** — View Orders (New/Preparing) → See All Items → Mark Working → Update Item Status Inline → All Ready → Auto "Pending for Bill".
- **Main Page Design**: Display orders with status **"New"** or **"Preparing"** in a card-based layout (similar to cashier's pending orders page). Each order card shows all items with status controls, allowing BOH staff to work on items directly without navigating to detail pages.
- **UI**: **Kitchen Display System (KDS) style** — large text, clear status indicators, card-based grid layout, touch-friendly, responsive.
- **APIs**: Auth, orders (list with items: `GET /orders?status_in=New,Preparing&include_items=true`), fulfillment (start, assign, complete), order-items (status update), stores (ui-labels, languages), products/categories (for display).
- **Key Features**: 
  - Prep queue showing New/Preparing orders with all items visible
  - Item-level status tracking (update directly from order card)
  - Order and item notes display
  - Customer information display
  - Auto-update to "Pending for Bill" when all items ready
  - Prep station filtering and sorting
  - Multi-language support
  - Real-time updates via polling
  - Toast notifications for user feedback
  - Loading and empty states
  - Error handling and accessibility

This guide provides comprehensive implementation details to start building the back of house portal and keep it aligned with both MiniStore requirements and current kitchen display system practices.

---

**Last Updated**: 2024
**Version**: 1.0
