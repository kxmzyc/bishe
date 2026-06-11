# Audit Plan: Academic warning for low score threshold or excessive failed courses.

Project: `student_score_system`
Feature slug: `academic-warning`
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

- Backend endpoint exists for `GET /api/stat/score-warning`.
- Frontend page exists for `Academic warning page`.
- Smoke evidence proves: Low-score students appear in the warning list.
- `build_log.json` records the implemented feature status after real code generation.
