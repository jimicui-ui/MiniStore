---
name: ministore-improvement
description: Guides improvement work on MiniStore in maintenance phase: solution finished, major scenarios tested; prioritization, suggested next steps, and change checklist. Use when improving, refactoring, adding small features, or planning what to do next.
---

# MiniStore Improvement (Maintenance Phase)

## When to use this skill

The MiniStore solution is **finished** for Standard Phase 1; **major scenarios are already tested**. Use this skill when:
- Planning or implementing **improvements** (reliability, UX, consistency)
- Deciding **what to do next**
- Refactoring or adding **small features** without changing core flows
- Aligning with **documented gaps and suggested next steps**

## Authority document

**`doc/SOLUTION_ANALYSIS.md`** is the single source of truth for:
- What works well
- Gaps and missing pieces (with actions)
- Non-blocking improvements
- Prioritized suggested next steps (quick wins, medium effort, larger/optional)
- Small restaurant/coffee shop improvement lists

Always **read or reference SOLUTION_ANALYSIS.md** when proposing or implementing improvements so changes align with documented priorities.

## Improvement workflow

1. **Confirm scope** — Is this a fix (gap), a consistency/UX improvement, or a new small feature? Match to SOLUTION_ANALYSIS sections (e.g. §3 Gaps, §4 Improvements, §8 Small restaurant, §9 Suggested next steps).
2. **Check priority** — Prefer: high-impact fixes first (e.g. BOH empty order objects, session/token alignment), then quick wins (§9 table), then medium/larger items.
3. **One change at a time** — Prefer single-purpose changes so they can be tested and reverted independently.
4. **Preserve behavior** — For improvements, do not change existing happy-path behavior unless the doc explicitly says so (e.g. removing debug code is intentional).
5. **Update docs if needed** — If you fix a gap or complete a suggested step, consider a short note in SOLUTION_ANALYSIS or the relevant requirement doc so the next person knows it’s done.

## Quick reference: suggested next steps (from SOLUTION_ANALYSIS §9)

- **Quick wins:** Admin token refresh on 401; fulfillment API return assignee display name; Cashier show last-updated time on Pending Orders; BOH Retry button styling in empty state.
- **Medium:** BOH optional sound/flash for new orders; BOH folder rename to `backofhouse`; shared constants for item status labels; backend orders list filter by `assigned_to_user_id`.
- **Larger/optional:** Daily summary, one-command start, health/status page, product description on order items.
- **Fixes to consider:** Investigate any remaining empty order (backend logs); remove or document unused BOH `searchOrder`.

## Change checklist (before finishing a change)

- [ ] Change matches SOLUTION_ANALYSIS or requirement doc intent.
- [ ] No new `console.log` or debug UI in production path (or guarded with `NODE_ENV === 'development'`).
- [ ] Existing tests still pass; add or adjust tests if behavior changed.
- [ ] No Windows-only paths in scripts/docs (use forward slashes).
- [ ] If touching API or responses, backend and frontend stay in sync (see ministore-api-and-backend skill).

For detailed step-by-step tables and “where to change” file hints, see [reference.md](reference.md).
