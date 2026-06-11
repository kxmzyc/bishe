# Audit Plan: Borrowing rule validation for maximum borrow count, loan period, and renewal limit.

Project: `library_borrow_system`
Feature slug: `borrowing-rule-validation`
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

- Backend endpoint exists for `POST /api/borrow/checkout`.
- Frontend page exists for `Borrow-return desk`.
- Smoke evidence proves: Borrowing over the reader limit is rejected.
- `build_log.json` records the implemented feature status after real code generation.
