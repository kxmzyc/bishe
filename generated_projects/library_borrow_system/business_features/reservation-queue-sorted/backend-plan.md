# Backend Plan: Reservation queue sorted by reservation time and triggered when a copy is returned.

Project: `library_borrow_system`
Feature slug: `reservation-queue-sorted`
Stage: `planned`

## API Focus

- `GET /api/reservations/queue`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

- Administrators maintain book catalogs, physical copies, readers, and borrowing rules.
- Readers borrow, renew, and return books; the system calculates due dates and overdue status.
- When no copy is available, readers reserve books and the system notifies the reservation queue.

## Acceptance Target

- Overdue records can be calculated and summarized.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/library_borrow_system/docs/` after implementation.
