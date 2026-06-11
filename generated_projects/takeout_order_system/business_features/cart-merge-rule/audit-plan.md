# Audit Plan: Cart merge rule that combines identical dishes and blocks checkout when inventory is insufficient.

Project: `takeout_order_system`
Feature slug: `cart-merge-rule`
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

- Backend endpoint exists for `POST /api/cart/items`.
- Frontend page exists for `Cart checkout page`.
- Smoke evidence proves: Checkout is rejected when inventory is insufficient.
- `build_log.json` records the implemented feature status after real code generation.
