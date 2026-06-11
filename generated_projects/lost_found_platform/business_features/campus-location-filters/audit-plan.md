# Audit Plan: Campus location filters for teaching buildings, dormitories, dining halls, and sports areas.

Project: `lost_found_platform`
Feature slug: `campus-location-filters`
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

- Backend endpoint exists for `GET /api/location/tree`.
- Frontend page exists for `Location filter page`.
- Smoke evidence proves: Records can be searched by category and campus location.
- `build_log.json` records the implemented feature status after real code generation.
