# Backend Plan: Report review workflow: pending, hidden, rejected, restored.

Project: `campus_forum_system`
Feature slug: `report-review-workflow`
Stage: `planned`

## API Focus

- `POST /api/posts/{id}/report`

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

- Reports must be reviewed before final action.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/campus_forum_system/docs/` after implementation.
