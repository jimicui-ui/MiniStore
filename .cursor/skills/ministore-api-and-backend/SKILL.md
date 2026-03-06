---
name: ministore-api-and-backend
description: Backend and API conventions for MiniStore: FastAPI structure, routes, schemas, pagination, auth, and how frontends call the API. Use when touching backend code, API contracts, or frontend API calls.
---

# MiniStore API and Backend

## Backend layout (`src/backend/`)

- **`api/`** — HTTP layer: `main.py` (app, `/health`), `routes/` (one module per area), `schemas/` (Pydantic request/response), `middleware/`, `dependencies.py` (get_db, get_current_user, role helpers).
- **`domain/`** — Business logic: `models/` (SQLAlchemy), `services/` (e.g. OrderService, AuthService). Routes call services; services use models and db session.
- **`config.py`** — Settings (DB URL, JWT secret, token expiry, etc.). Use env vars for secrets.
- **`db/`** — Migrations, scripts (e.g. seed_data).

All API routes are mounted under **`/api/v1`** (see `api/main.py`). Docs: `/docs`, `/redoc`. Health: `GET /health`.

## API response shapes

- **Single resource:** `{"data": <object>}`. Frontend receives the object (axios interceptor returns `response.data`).
- **Paginated list:** Backend returns `PaginatedResponse(data=..., pagination=PaginationMeta(...))` → JSON `{ "data": [...], "pagination": { "page", "limit", "total", ... } }`. Frontend gets that object; use `response.data` and `response.pagination` when present.
- **Errors:** Standard HTTP status; error handler in middleware can return JSON body. Frontends handle `error.response?.status` (e,.g. 401 → logout/redirect).

When adding or changing an endpoint, keep these shapes so existing frontend usage (e.g. BOH/Cashier expecting `response.data` and optionally `response.pagination`) does not break.

## Auth

- **Login:** `POST /api/v1/auth/login`; **refresh:** `POST /api/v1/auth/refresh`; **me:** `GET /api/v1/auth/me`.
- JWT in `Authorization: Bearer <access_token>`. Backend: `access_token_expire_minutes` in config (align with 24h session if desired); see SOLUTION_ANALYSIS.
- Roles: Admin, Cashier, BackOfHouseStaff. Use `get_current_user` and role-specific dependencies in routes.

Frontends: axios client with baseURL `{API_BASE_URL}/api/v1`; request interceptor adds Bearer token; response interceptor often returns `response.data`. Admin currently does not retry with refresh on 401 (improvement #1 in SOLUTION_ANALYSIS).

## Orders and list endpoints

- **List orders:** `GET /api/v1/orders` — query params include `store_id`, `status`, `status_in` (comma-separated), `order_type`, `from_date`/`to_date`, `include_items`, `page`, `limit`, `language`, etc. Returns paginated; when `include_items=true`, each order includes items (and options). BOH prep queue uses `status_in=New,Preparing,Paid`.
- **Order items status:** `PUT /api/v1/order-items/{id}/status` for item-level status (pending → start_making → item_done → ready_for_pickup). When all items reach ready_for_pickup, order status becomes "Pending for Bill".
- Backend must not return empty order objects: validate/serialize with error handling and logging (see SOLUTION_ANALYSIS §3.1). Frontends often guard with `Array.isArray(response.data) ? response.data : response?.data ?? []` and filter out invalid entries.

## Frontend API client pattern

- Each app has a central API client (e.g. `src/admin/src/services/api.js`): axios instance with `baseURL = ${API_BASE_URL}/api/v1`, request interceptor (session check, Bearer token), response interceptor returning `response.data` (and on 401 clearing tokens and redirecting to login).
- Services (e.g. `orders.js`, `reports.js`) import this client and call `apiClient.get/post/put/delete(...)`. They receive the unwrapped body (object or `{ data, pagination }`).
- Use `doc/requirement.api.summary.md` for the full endpoint list. When adding a new endpoint, add it there and keep request/response consistent with existing patterns (single `data` or paginated `data` + `pagination`).

## Database

- **MSSQL.** Dev: localhost:1433, database `MiniStore`. Connection via config (env); never commit credentials.
- Domain models in `domain/models/`; Pydantic schemas in `api/schemas/`. For new fields (e.g. `product_description_snapshot` on order items), add to model, migration, and response schema, and set on create/update.

For detailed endpoint list and request/response shapes, see [reference.md](reference.md) and `doc/requirement.api.summary.md`.
