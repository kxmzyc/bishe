# Frontend Plan: Used book market page

Project: `used_book_trade_system`
Feature slug: `book-state-transitions`
Stage: `planned`

## Page Focus

- Page: `Used book market page`
- API: `POST /api/offers/{id}/accept`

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

- Sold books cannot be ordered again.
