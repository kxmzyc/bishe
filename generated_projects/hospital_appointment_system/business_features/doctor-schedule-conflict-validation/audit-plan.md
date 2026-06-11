# Audit Plan: Doctor schedule conflict validation for the same doctor and time range.

Project: `hospital_appointment_system`
Feature slug: `doctor-schedule-conflict-validation`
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

- Backend endpoint exists for `GET /api/appointments/available`.
- Frontend page exists for `Doctor schedule page`.
- Smoke evidence proves: Doctor schedules cannot overlap.
- `build_log.json` records the implemented feature status after real code generation.
