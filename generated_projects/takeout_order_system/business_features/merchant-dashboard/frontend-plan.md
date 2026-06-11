# Frontend Plan: Merchant order desk

Project: `takeout_order_system`
Feature slug: `merchant-dashboard`
Stage: `planned`

## Page Focus

- Page: `Merchant order desk`
- API: `GET /api/stat/takeout-dashboard`

## User Flow

- Merchants maintain categories, dishes, inventory, price, and shelf status.
- Customers browse menus, add dishes to cart, choose address, and submit orders.
- Merchants accept orders and move them through preparing, delivering, completed, or cancelled states.

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- Merchants can view daily operating statistics.
