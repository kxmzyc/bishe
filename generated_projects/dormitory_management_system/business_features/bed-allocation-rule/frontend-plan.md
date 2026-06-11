# Frontend Plan: Bed allocation page

Project: `dormitory_management_system`
Feature slug: `bed-allocation-rule`
Stage: `planned`

## Page Focus

- Page: `Bed allocation page`
- API: `POST /api/dorm/assign-bed`

## User Flow

- Administrators maintain buildings, rooms, beds, and student occupancy relations.
- Students submit room transfer or repair requests, and dorm managers review and process them.
- Dorm managers record visitors and hygiene inspections to produce dormitory score records.

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- Students cannot be assigned to a full room.
