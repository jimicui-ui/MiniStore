# MiniStore – Playwright tests (API + Admin)

Playwright tests for the **Backend API** and **Admin** app, all under this `tests/` folder.

## Prerequisites

- **Node.js** (v18+)
- **Backend** running at `http://localhost:8000` (default)
- **Admin** running at `http://localhost:3000` (default)
- **Database** with at least one admin user (e.g. `admin@ministore.local` / `admin123` from seed)

## Setup

```bash
cd tests
npm install
npx playwright install
```

Optional: set env vars if different from defaults: `BASE_URL_API` (default `http://localhost:8000`), `BASE_URL_ADMIN` (default `http://localhost:3000`), `ADMIN_EMAIL` (default `admin@ministore.local`), `ADMIN_PASSWORD` (default `admin123`).

## Run tests

- **All (API + Admin):**  
  `npm test` or `npx playwright test`
- **API only:**  
  `npm run test:api` or `npx playwright test --project=api`
- **Admin only:**  
  `npm run test:admin` or `npx playwright test --project=admin`
- **With UI:**  
  `npm run test:ui`
- **Report:**  
  `npm run report` (opens last HTML report)

## Layout

- `api/` – API tests (health, auth, stores) using Playwright `request`
- `admin/` – Admin E2E tests:
  - `login.spec.js` – login page, invalid/valid login
  - `dashboard.spec.js` – dashboard nav, navigate to Products/Orders
  - `pages.spec.js` – smoke tests: each main page loads (Dashboard, Products, Categories, Orders, Users, Settings, Discounts, Tables, BackOfHouse, Payments, Reports, UI Labels)
  - `subroutes.spec.js` – smoke tests for sub-routes: create pages (products/new, categories/new, users/new, discounts/new, tables/new), settings (hours, branding), and edit/detail pages (products/1, categories/1, users/1, discounts/1, tables/1, orders/1)
  - `flows.spec.js` – critical user flows: logout, list “Add” navigation (Products, Categories), create category (form submit, success toast, list), delete category (modal cancel + full create-then-delete), dashboard Refresh, search filter input, BOH Adjust modal (open/cancel)
- `playwright.config.js` – projects: `api`, `admin`
- `package.json` – scripts and `@playwright/test` dependency

## Notes

- API tests hit the real backend; Admin tests use a real browser against the Admin app.
- If login fails, ensure the backend is up and the DB has a user matching `ADMIN_EMAIL` / `ADMIN_PASSWORD`.
