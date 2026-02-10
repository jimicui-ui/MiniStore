# MiniStore – Playwright tests (API, Admin, BOH, Cashier)

Playwright tests for the **Backend API**, **Admin**, **BOH (Back of House)**, and **Cashier** apps, all under this `tests/` folder.

## Prerequisites

- **Node.js** (v18+)
- **Backend** running at `http://localhost:8000` (default)
- **Admin** at `http://localhost:3000` (default)
- **BOH** at `http://localhost:3003` (default)
- **Cashier** at `http://localhost:3002` (default)
- **Database** with at least one user (e.g. `admin@ministore.local` / `admin123` from seed; same user can be used for BOH/Cashier if roles allow)

## Setup

```bash
cd tests
npm install
npx playwright install
```

Optional env vars: `BASE_URL_API`, `BASE_URL_ADMIN`, `BASE_URL_BOH`, `BASE_URL_CASHIER`; `ADMIN_EMAIL`, `ADMIN_PASSWORD`; `BOH_EMAIL`, `BOH_PASSWORD`; `CASHIER_EMAIL`, `CASHIER_PASSWORD`. Default logins: BOH and Cashier both use `tt@ministore.com` / `tt123456` so one user can run all UI tests. For a dedicated BOH user set `BOH_EMAIL=boh@ministore.com` (and `BOH_PASSWORD` if different). Override with `BOH_EMAIL`, `BOH_PASSWORD`, `CASHIER_EMAIL`, `CASHIER_PASSWORD` if needed.

## Run tests

- **All projects:**  
  `npm test` or `npx playwright test`
- **API only:**  
  `npm run test:api`
- **Admin only:**  
  `npm run test:admin`
- **BOH only:**  
  `npm run test:boh`
- **Cashier only:**  
  `npm run test:cashier`
- **With UI:**  
  `npm run test:ui`
- **Report:**  
  `npm run report`

## Layout

- `api/` – API tests (health, auth, stores) using Playwright `request`
- `admin/` – Admin E2E: login, dashboard, pages smoke, subroutes, flows
- `boh/` – BOH UI/UX tests:
  - `login.spec.js` – login page, invalid/valid login, redirect to Prep Queue
  - `pages.spec.js` – Prep Queue (header, Updated time, filters, empty state Retry), My Orders, Settings (incl. new order sound), Refresh, navigation
- `cashier/` – Cashier UI/UX tests:
  - `login.spec.js` – login page, invalid/valid login, redirect to POS
  - `pages.spec.js` – POS, Pending Orders (Updated time), Orders (Today, All/Unpaid/Paid quick filters), Settings, navigation
  - `flows.spec.js` – order detail Receipt View/Print/Reprint, Orders list Reprint button
- `playwright.config.js` – projects: `api`, `admin`, `boh`, `cashier`
- `package.json` – scripts and `@playwright/test` dependency

## Notes

- API tests hit the real backend; UI projects use a real browser against each app.
- If BOH or Cashier login fails, ensure backend is up and the user has the right role (BackOfHouseStaff / Cashier or Admin).
