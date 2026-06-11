# Frontend Plan: Bargaining page

Project: `used_book_trade_system`
Feature slug: `bargaining-workflow`
Stage: `planned`

## Page Focus

- Page: `Bargaining page`
- API: `POST /api/books/{id}/offer`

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

- Accepting an offer creates or updates a trade order.
