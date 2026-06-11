# Audit Plan: Book state transitions: on sale, locked, sold, removed.

Project: `used_book_trade_system`
Feature slug: `book-state-transitions`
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

- Backend endpoint exists for `POST /api/offers/{id}/accept`.
- Frontend page exists for `Used book market page`.
- Smoke evidence proves: Sold books cannot be ordered again.
- `build_log.json` records the implemented feature status after real code generation.
