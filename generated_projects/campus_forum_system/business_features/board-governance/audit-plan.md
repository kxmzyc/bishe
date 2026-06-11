# Audit Plan: Board governance with moderator permissions, pinned posts, featured posts, and locked posts.

Project: `campus_forum_system`
Feature slug: `board-governance`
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

- Backend endpoint exists for `POST /api/posts/{id}/like`.
- Frontend page exists for `Board management page`.
- Smoke evidence proves: Administrators can pin and lock posts.
- `build_log.json` records the implemented feature status after real code generation.
