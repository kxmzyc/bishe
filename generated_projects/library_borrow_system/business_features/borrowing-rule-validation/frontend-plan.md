# Frontend Plan: Borrow-return desk

Project: `library_borrow_system`
Feature slug: `borrowing-rule-validation`
Stage: `planned`

## Page Focus

- Page: `Borrow-return desk`
- API: `POST /api/borrow/checkout`

## User Flow

- Administrators maintain book catalogs, physical copies, readers, and borrowing rules.
- Readers borrow, renew, and return books; the system calculates due dates and overdue status.
- When no copy is available, readers reserve books and the system notifies the reservation queue.

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- Borrowing over the reader limit is rejected.
