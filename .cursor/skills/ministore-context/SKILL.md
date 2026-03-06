---
name: ministore-context
description: Orients the agent to the MiniStore solution: components, tech stack, and where to find code and docs. Use when working on MiniStore, exploring the codebase, or answering questions about the solution structure.
---

# MiniStore Solution Context

## Solution status

MiniStore is a **maintenance-phase** project: the solution is **finished** for Standard Phase 1, and **major scenarios are already tested**. The next focus is **improvements** (reliability, UX, consistency), not greenfield feature build. See the improvement skill for prioritization and next steps.

## Components

| Component   | Tech           | Path (under `src/`) | Dev port | Purpose |
|------------|----------------|---------------------|----------|---------|
| **Admin**  | React, Vite    | `admin/`            | 3000     | Store config, products, orders, users, tables, discounts, branding, reports |
| **Cashier**| React, Vite    | `cashier/`          | 3001     | POS, order creation, pending orders, payments, receipts, refunds |
| **BackOfHouse (BOH)** | React, Vite | `backofhouse/`      | 3003     | Prep queue, item-level status (Placed order → Preparing → Ready for pickup) |
| **Backend**| FastAPI, MSSQL | `backend/`          | 8000     | REST API, auth, orders, fulfillment, products, stores |

Customer Order Portal is **deferred** (Phase 2). Backend APIs and schema already support it.

## Where to find things

- **Requirements and analysis:** `doc/`
  - `requirement.main.md` — high-level product and phases
  - `requirement.admin.md`, `requirement.cashier.md`, `requirement.backofhouse.md`, `requirement.backend.md` — per-component
  - `requirement.api.summary.md` — API endpoints
  - `requirement.scenarios.md` — workflows and diagrams
  - `SOLUTION_ANALYSIS.md` — what works, gaps, improvement checklist, suggested next steps
- **Admin app:** `src/admin/` — `DEVELOPMENT_STEPS.md`, `VERIFICATION_CHECKLIST.md`, `README.md` for local context
- **Backend:** `src/backend/` — `api/` (routes, schemas, middleware), `domain/` (models, services), `db/`, `config.py`
- **Frontends:** Each portal under `src/<admin|cashier|backofhouse>/` with `src/` subfolders: `pages/`, `components/`, `services/`, `context/`, etc.

## Conventions

- **Code under `src/` only** — requirements and docs in `doc/` (and app-level docs under each app).
- **API versioning:** `/api/v1/...`
- **Auth:** JWT + refresh; roles Admin, Cashier, BackOfHouseStaff. BOH/Cashier use 24h frontend session idle; Admin relies on token (optional parity).
- **Order flow:** Create order → BOH prep (item statuses) → auto "Pending for Bill" when all items ready → Cashier pay → Done.
- **Database:** Microsoft SQL Server (MSSQL). Dev: `localhost:1433`, DB name `MiniStore`.

When making changes, prefer aligning with existing patterns in the same portal or backend area; for improvement ideas and priority, use the ministore-improvement skill and `doc/SOLUTION_ANALYSIS.md`.
