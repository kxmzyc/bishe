# Audit Plan: Bargaining workflow: buyer offer, seller accept or reject, final price written to order.

Project: `used_book_trade_system`
Feature slug: `bargaining-workflow`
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

- Backend endpoint exists for `POST /api/books/{id}/offer`.
- Frontend page exists for `Bargaining page`.
- Smoke evidence proves: Accepting an offer creates or updates a trade order.
- `build_log.json` records the implemented feature status after real code generation.
