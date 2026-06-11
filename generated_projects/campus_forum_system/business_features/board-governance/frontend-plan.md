# Frontend Plan: Board management page

Project: `campus_forum_system`
Feature slug: `board-governance`
Stage: `planned`

## Page Focus

- Page: `Board management page`
- API: `POST /api/posts/{id}/like`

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

- Administrators can pin and lock posts.
