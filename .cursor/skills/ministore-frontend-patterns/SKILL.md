---
name: ministore-frontend-patterns
description: Frontend structure and patterns for MiniStore React portals (Admin, Cashier, BackOfHouse): app layout, contexts, services, and API usage. Use when changing or adding UI, pages, or frontend logic in any portal.
---

# MiniStore Frontend Patterns

## Portal layout (each app under `src/<admin|cashier|backofhouse>/`)

Each portal is a separate React + Vite app with its own `package.json` and dev server (ports 3000, 3001, 3003). Shared structure:

- **`src/`** — `App.jsx`, `main.jsx`, `index.html`
- **`src/pages/`** — route-level pages (e.g. PrepQueue, PendingOrders, Dashboard)
- **`src/components/`** — reusable UI (common/, queue/, etc.)
- **`src/context/`** — React context providers and hooks
- **`src/services/`** — API layer: import shared api client, expose functions that call endpoints
- **`src/routes/`** — route config and protected route wrappers
- **`src/styles/`** — global and component CSS

BOH app lives under `src/backofhouse/` (lowercase, consistent with admin/cashier).

## App bootstrap and providers

Typical wrap order in `App.jsx`: **ErrorBoundary** → **BrowserRouter** → **AuthProvider** → **LanguageProvider** → **ToastProvider** → **AppRoutes**. Add new providers inside this tree as needed.

## Contexts and hooks

- **AuthContext** — `useAuth()`: `user`, login/logout, token state. Used for store_id, role, and guarding routes.
- **LanguageContext** — `useLanguage()`: `language` (e.g. en/fr/zh), used in API params and UI labels.
- **ToastContext** — `useToast()`: `showSuccess`, `showError` (and similar) for notifications.

Use these hooks in pages and components instead of prop-drilling. When calling APIs that support language, pass `language` from `useLanguage()` in request params.

## Services and API

- Each app has a central **API client** in `src/services/api.js` (or similar): axios instance, baseURL `/api/v1`, request interceptor (session activity, Bearer token), response interceptor (return `response.data`, on 401 clear tokens and redirect to login). See ministore-api-and-backend skill.
- **Feature services** (e.g. `orders.js`, `fulfillment.js`) import the api client and export functions like `listPrepQueue(params)`, `updateItemStatus(id, payload)`. They return the unwrapped response (object or `{ data, pagination }`). Callers in pages handle that shape (e.g. `response.data` for lists, filter invalid entries if needed).

## Handling list responses

Backend paginated endpoints return `{ data: [...], pagination: {...} }`. The axios interceptor returns `response.data`, so the service caller receives that object. In components:

- Use `Array.isArray(response?.data) ? response.data : (response?.data ?? [])` when the backend might return a single object or inconsistent shape, and filter out empty or invalid items if the backend ever returns malformed entries (see SOLUTION_ANALYSIS).

## Styling and assets

- Global styles in `src/styles/`; component-specific CSS next to the component (e.g. `PrepQueue.css`). Use existing class names and layout patterns (e.g. grid, flex) for consistency.
- For BOH/Cashier: prefer touch-friendly targets and clear typography; optional dark/high-contrast theme is noted in SOLUTION_ANALYSIS as an improvement.

## Consistency with other portals

- **Item status labels** (Placed order, Preparing, Ready for pickup, Done) should match across BOH and Cashier; consider shared constants or i18n keys (improvement #7 in SOLUTION_ANALYSIS).
- **Session/timeout:** Cashier and BOH use 24h idle session and activity check; Admin currently does not (improvement: add token refresh on 401).

When adding a new page or feature, follow the same pattern: page in `pages/`, API calls in `services/`, use contexts for auth/language/toast, and handle response shape as above.
