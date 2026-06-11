# Audit Plan: Lost/found matching based on category, location, time window, and keywords.

Project: `lost_found_platform`
Feature slug: `lost-found-matching`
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

- Backend endpoint exists for `POST /api/lost-found/publish`.
- Frontend page exists for `Lost/found publishing page`.
- Smoke evidence proves: Publishing a record can generate similar candidate matches.
- `build_log.json` records the implemented feature status after real code generation.
