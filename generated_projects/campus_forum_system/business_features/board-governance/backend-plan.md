# Backend Plan: Board governance with moderator permissions, pinned posts, featured posts, and locked posts.

Project: `campus_forum_system`
Feature slug: `board-governance`
Stage: `planned`

## API Focus

- `POST /api/posts/{id}/like`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

- Users publish posts in boards with tags, pinned status, and featured status.
- Users comment, like, and collect posts, and the system updates post popularity.
- Administrators review reports and hide, delete, reject, or restore content.

## Acceptance Target

- Administrators can pin and lock posts.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/campus_forum_system/docs/` after implementation.
