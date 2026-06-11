# Audit Plan: Order state machine: pending payment, paid, accepted, delivering, completed, cancelled.

Project: `takeout_order_system`
Feature slug: `order-state-machine`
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

- Backend endpoint exists for `POST /api/orders/checkout`.
- Frontend page exists for `Merchant order desk`.
- Smoke evidence proves: Orders can move through the full business state chain.
- `build_log.json` records the implemented feature status after real code generation.
