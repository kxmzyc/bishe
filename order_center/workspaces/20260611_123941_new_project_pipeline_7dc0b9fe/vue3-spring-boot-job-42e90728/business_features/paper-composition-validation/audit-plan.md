# Audit Plan: Paper composition validation for duplicate questions, question type quota, total score, and subject consistency.

Project: `online_exam_system`
Feature slug: `paper-composition-validation`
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

- Backend endpoint exists for `POST /api/exam-paper/compose`.
- Frontend page exists for `Paper composition workspace`.
- Smoke evidence proves: A paper can be created only when total score and question rules are valid.
- `build_log.json` records the implemented feature status after real code generation.
