# Audit Plan: Bed allocation rule that filters available beds and respects room capacity.

Project: `dormitory_management_system`
Feature slug: `bed-allocation-rule`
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

- Backend endpoint exists for `POST /api/dorm/assign-bed`.
- Frontend page exists for `Bed allocation page`.
- Smoke evidence proves: Students cannot be assigned to a full room.
- `build_log.json` records the implemented feature status after real code generation.
