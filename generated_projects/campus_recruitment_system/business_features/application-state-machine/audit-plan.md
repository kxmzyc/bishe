# Audit Plan: Application state machine: submitted, screening, interviewing, accepted, rejected.

Project: `campus_recruitment_system`
Feature slug: `application-state-machine`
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

- Backend endpoint exists for `POST /api/applications`.
- Frontend page exists for `Resume application page`.
- Smoke evidence proves: Students can apply to active jobs.
- `build_log.json` records the implemented feature status after real code generation.
