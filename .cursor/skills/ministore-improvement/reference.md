# MiniStore Improvement — Reference

## Suggested next steps (detailed)

From `doc/SOLUTION_ANALYSIS.md` §9. Use this when implementing a specific improvement.

### Quick wins

| # | What | Where / How |
|---|------|-------------|
| 1 | Admin: token refresh on 401 | `src/admin/src/services/api.js` — add `tryRefresh()` and use in response interceptor before redirect. |
| 2 | Fulfillment API: return assignee display name | Backend: fulfillment schema + route that loads `assigned_user` and serializes `{ id, display_name }`. |
| 3 | Cashier: last-updated time on Pending Orders | `src/cashier/src/pages/PendingOrders.jsx` — display `lastRefresh` (e.g. "Updated 10:32 AM"). |
| 4 | BOH: Retry button styling in empty state | `src/backofhouse/src/pages/PrepQueue.jsx` (+ `PrepQueue.css` if needed); use same class as header Refresh. |

### Medium effort

| # | What | Where / How |
|---|------|-------------|
| 5 | BOH: optional sound or flash for new orders | PrepQueue: compare previous vs current orders after load; optional Settings toggle "New order sound". |
| 6 | BOH folder rename: BackOfHouse → backofhouse | Rename folder; update scripts, README, docs that reference the path. |
| 7 | Shared constants for item status labels | e.g. shared constants file imported by PendingOrders and OrderCard (BOH/Cashier). |
| 8 | Backend: orders list filter by assigned_to_user_id | `list_orders` (or BOH endpoint): accept `assigned_to_user_id`, join fulfillment_tasks and filter. |

### Larger or optional

| # | What | Where / How |
|---|------|-------------|
| 9 | Daily summary for owner | New report or Admin dashboard widget; backend report endpoint if not present. |
| 10 | One-command or one-script start | Root `package.json` scripts or `docker-compose.yml` or small script. |
| 11 | Health/status page | Backend has `/health`; add optional DB ping; frontend simple /status that calls it. |
| 12 | Product description on order items | Backend: add `product_description_snapshot` to OrderItem and OrderItemResponse; set when creating items. |

### Fixes to consider

| # | What | Where / How |
|---|------|-------------|
| 13 | Investigate remaining empty order | Backend logs "Order serialization skipped for order id=X"; fix root cause (missing field, bad data). |
| 14 | Unused BOH searchOrder | `src/backofhouse/src/services/orders.js` — remove or document for future "Search order by number". |

## Gaps (from SOLUTION_ANALYSIS §3) — already-addressed or in progress

- Backend orders list empty objects: add error handling/logging around `OrderResponse.model_validate(o)`; ensure `include_items` and required fields.
- Token expiration vs 24h session: extend `access_token_expire_minutes` or ensure robust refresh.
- Admin session: optional 24h idle + activity check for parity with Cashier/BOH.
- BOH debug/test code: remove or dev-guard console logs, test buttons, debug bar; shorten empty-state copy.
- BOH folder naming: optional rename to `backofhouse`.
- Product description snapshot: add to backend or remove from frontend.
- Backend error logging: replace TODO in middleware with real logging.

Refer to `doc/SOLUTION_ANALYSIS.md` for full text and any updates.
