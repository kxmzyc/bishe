# Audit Plan: Overdue calculation based on due date, overdue days, and fine amount.

Project: `library_borrow_system`
Feature slug: `overdue-calculation`
Stage: `planned`

## Required Planning Artifacts

- feature-plan.json
- backend-plan.md
- frontend-plan.md
- smoke-plan.json
- audit-plan.md

## Current Checks

- `feature-plan.json` contains project slug, feature slug, API focus, frontend page, and acceptance check.
- `backend-plan.md`, `frontend-plan.md`, `smoke-plan.json`, and `audit-plan.md` exist beside the feature plan.
- The project `manifest.json` records this feature under `business_feature_scaffold`.

## Future Implementation Checks

- Backend endpoint exists for `POST /api/borrow/{id}/renew`.
- Frontend page exists for `Overdue processing page`.
- Smoke evidence proves: Returning a book can trigger the reservation queue.
- `build_log.json` records the implemented feature status after real code generation.
