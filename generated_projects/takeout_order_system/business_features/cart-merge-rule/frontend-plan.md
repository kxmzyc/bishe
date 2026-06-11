# Frontend Plan: Cart checkout page

Project: `takeout_order_system`
Feature slug: `cart-merge-rule`
Stage: `planned`

## Page Focus

- Page: `Cart checkout page`
- API: `POST /api/cart/items`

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

- Checkout is rejected when inventory is insufficient.
