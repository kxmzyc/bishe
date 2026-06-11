# Audit Plan: Appointment inventory control that occupies slots on booking and releases them on cancellation.

Project: `hospital_appointment_system`
Feature slug: `appointment-inventory-control`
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

- Backend endpoint exists for `POST /api/schedules`.
- Frontend page exists for `Appointment booking page`.
- Smoke evidence proves: Booking is rejected when appointment slots are full.
- `build_log.json` records the implemented feature status after real code generation.
