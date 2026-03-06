# MiniStore API and Backend — Reference

## Common schemas (`api/schemas/common.py`)

- **PaginationMeta:** `page`, `limit`, `total`, `total_pages`, `has_next`, `has_prev`
- **PaginatedResponse[T]:** `data: List[T]`, `pagination: PaginationMeta`
- **SuccessResponse[T]:** `data: T` (single resource)
- **ErrorDetail / ErrorResponse:** for structured error bodies

## Endpoint list

Full list: **`doc/requirement.api.summary.md`**. Areas: auth, stores, users/roles, categories, products, product options, translations, orders, order items, fulfillment, payments, receipts, tables, discounts, backofhouse, ui-labels, reports, files/branding.

## Adding a new endpoint

1. Add route in `api/routes/<area>.py`; use `Depends(get_db)`, `Depends(get_current_user)` or role-specific dependency.
2. Add or reuse schema in `api/schemas/`. For lists, return `PaginatedResponse(data=..., pagination=PaginationMeta(...))`.
3. Implement or extend service in `domain/services/`.
4. Update `doc/requirement.api.summary.md` and any frontend service that will call it.
5. Ensure frontend handles response shape: single `response.data` or `response.data` + `response.pagination`.

## Config and env

- Backend: `config.py` reads env (e.g. DB URL, `jwt_secret_key`, `access_token_expire_minutes`). Use env for all secrets.
- Frontends: `VITE_API_BASE_URL`, `VITE_API_VERSION`, `VITE_SESSION_TIMEOUT_HOURS` (optional). Build-time only for Vite.
