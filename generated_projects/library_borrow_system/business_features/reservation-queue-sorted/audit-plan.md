# Audit Plan: Reservation queue sorted by reservation time and triggered when a copy is returned.

Project: `library_borrow_system`
Feature slug: `reservation-queue-sorted`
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

- Backend endpoint exists for `GET /api/reservations/queue`.
- Frontend page exists for `Reservation queue page`.
- Smoke evidence proves: Overdue records can be calculated and summarized.
- `build_log.json` records the implemented feature status after real code generation.
