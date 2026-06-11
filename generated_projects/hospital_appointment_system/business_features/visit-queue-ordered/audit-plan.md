# Audit Plan: Visit queue ordered by appointment time and check-in status.

Project: `hospital_appointment_system`
Feature slug: `visit-queue-ordered`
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

- Backend endpoint exists for `POST /api/appointments/{id}/check-in`.
- Frontend page exists for `Visit queue page`.
- Smoke evidence proves: Checked-in appointments enter the visit queue.
- `build_log.json` records the implemented feature status after real code generation.
