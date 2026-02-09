# MiniStore Playwright test guide

## What is covered

- **API (`api/`)**: Health, auth login/me, stores list. Uses Playwright `request` (no browser).
- **Admin (`admin/`)**: Login page, invalid login, successful login → dashboard, navigation to Products/Orders.

## Running API and Admin before tests

1. Start backend: from `src/backend`, run your usual command (e.g. `uvicorn api.main:app --reload --host 0.0.0.0 --port 8000`).
2. Start Admin: from `src/admin`, run `npm run dev` (Vite on port 3000).
3. From repo root: `cd tests && npm install && npx playwright install && npm test`.

## Environment variables

| Variable           | Default                    | Description                    |
|--------------------|----------------------------|--------------------------------|
| `BASE_URL_API`     | `http://localhost:8000`    | Backend base URL               |
| `BASE_URL_ADMIN`   | `http://localhost:3000`    | Admin app base URL             |
| `ADMIN_EMAIL`      | `admin@ministore.local`    | Admin user for login E2E       |
| `ADMIN_PASSWORD`   | `admin123`                 | Admin password for login E2E  |

Create a `.env` in `tests/` (or export in shell) if you need different values.

## Playwright vs other tests

- **Backend unit/integration**: `src/backend/tests/` (pytest) – run with pytest, no Playwright.
- **Admin unit tests**: `src/admin/tests/` (Vitest) – run with `npm test` in `src/admin`.
- **This folder**: E2E and API tests with Playwright; everything lives under root `tests/`.
