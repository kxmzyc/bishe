# Frontend Plan: User credit page

Project: `used_book_trade_system`
Feature slug: `user-credit-score`
Stage: `planned`

## Page Focus

- Page: `User credit page`
- API: `GET /api/users/{id}/credit`

## User Flow

- Sellers publish books with condition, price, course usage, and handover location.
- Buyers search books, make bargain offers, or place direct orders.
- Both sides confirm offline handover and submit mutual evaluations.

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- Completed trades can create evaluations.
