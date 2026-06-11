# Frontend Plan: Report review desk

Project: `campus_forum_system`
Feature slug: `report-review-workflow`
Stage: `planned`

## Page Focus

- Page: `Report review desk`
- API: `POST /api/posts/{id}/report`

## User Flow

- Users publish posts in boards with tags, pinned status, and featured status.
- Users comment, like, and collect posts, and the system updates post popularity.
- Administrators review reports and hide, delete, reject, or restore content.

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- Reports must be reviewed before final action.
