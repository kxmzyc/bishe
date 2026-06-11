# Audit Plan: Report review workflow: pending, hidden, rejected, restored.

Project: `campus_forum_system`
Feature slug: `report-review-workflow`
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

- Backend endpoint exists for `POST /api/posts/{id}/report`.
- Frontend page exists for `Report review desk`.
- Smoke evidence proves: Reports must be reviewed before final action.
- `build_log.json` records the implemented feature status after real code generation.
