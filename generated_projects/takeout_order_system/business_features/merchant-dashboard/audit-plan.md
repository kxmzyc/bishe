# Audit Plan: Merchant dashboard for daily order count, sales amount, and top-selling dishes.

Project: `takeout_order_system`
Feature slug: `merchant-dashboard`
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

- Backend endpoint exists for `GET /api/stat/takeout-dashboard`.
- Frontend page exists for `Merchant order desk`.
- Smoke evidence proves: Merchants can view daily operating statistics.
- `build_log.json` records the implemented feature status after real code generation.
