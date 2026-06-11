# Backend Plan: Lost/found matching based on category, location, time window, and keywords.

Project: `lost_found_platform`
Feature slug: `lost-found-matching`
Stage: `planned`

## API Focus

- `POST /api/lost-found/publish`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

- Users publish lost or found records with item category, place, time, description, and contact method.
- The system recommends possible matches by category, place, keyword, and time range.
- Claimants submit proof, and the publisher or administrator reviews the claim before completion.

## Acceptance Target

- Publishing a record can generate similar candidate matches.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/lost_found_platform/docs/` after implementation.
