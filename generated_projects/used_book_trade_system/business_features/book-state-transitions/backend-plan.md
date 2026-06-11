# Backend Plan: Book state transitions: on sale, locked, sold, removed.

Project: `used_book_trade_system`
Feature slug: `book-state-transitions`
Stage: `planned`

## API Focus

- `POST /api/offers/{id}/accept`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

- Sellers publish books with condition, price, course usage, and handover location.
- Buyers search books, make bargain offers, or place direct orders.
- Both sides confirm offline handover and submit mutual evaluations.

## Acceptance Target

- Sold books cannot be ordered again.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/used_book_trade_system/docs/` after implementation.
