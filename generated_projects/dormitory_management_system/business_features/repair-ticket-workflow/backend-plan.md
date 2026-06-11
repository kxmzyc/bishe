# Backend Plan: Repair ticket workflow: pending, processing, completed, evaluated.

Project: `dormitory_management_system`
Feature slug: `repair-ticket-workflow`
Stage: `planned`

## API Focus

- `POST /api/repair/{id}/process`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

- Administrators maintain buildings, rooms, beds, and student occupancy relations.
- Students submit room transfer or repair requests, and dorm managers review and process them.
- Dorm managers record visitors and hygiene inspections to produce dormitory score records.

## Acceptance Target

- Repair tickets can move through all workflow states.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/dormitory_management_system/docs/` after implementation.
