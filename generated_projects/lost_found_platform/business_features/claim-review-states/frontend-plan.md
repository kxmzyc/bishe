# Frontend Plan: Claim review page

Project: `lost_found_platform`
Feature slug: `claim-review-states`
Stage: `planned`

## Page Focus

- Page: `Claim review page`
- API: `POST /api/claim/{id}/review`

## User Flow

- Users publish lost or found records with item category, place, time, description, and contact method.
- The system recommends possible matches by category, place, keyword, and time range.
- Claimants submit proof, and the publisher or administrator reviews the claim before completion.

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- Claims must pass review before completion.
