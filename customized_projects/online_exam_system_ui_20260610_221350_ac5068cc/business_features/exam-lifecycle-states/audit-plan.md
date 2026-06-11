# Audit Plan: Exam lifecycle states: draft, published, active, ended, archived.

Project: `online_exam_system`
Feature slug: `exam-lifecycle-states`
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

- Backend endpoint exists for `POST /api/exam/publish`.
- Frontend page exists for `Exam publishing wizard`.
- Smoke evidence proves: An exam can be published only for valid target students and time windows.
- `build_log.json` records the implemented feature status after real code generation.
