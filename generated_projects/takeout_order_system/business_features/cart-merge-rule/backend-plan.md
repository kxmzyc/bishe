# Backend Plan: Cart merge rule that combines identical dishes and blocks checkout when inventory is insufficient.

Project: `takeout_order_system`
Feature slug: `cart-merge-rule`
Stage: `planned`

## API Focus

- `POST /api/cart/items`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

- Merchants maintain categories, dishes, inventory, price, and shelf status.
- Customers browse menus, add dishes to cart, choose address, and submit orders.
- Merchants accept orders and move them through preparing, delivering, completed, or cancelled states.

## Acceptance Target

- Checkout is rejected when inventory is insufficient.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/takeout_order_system/docs/` after implementation.
