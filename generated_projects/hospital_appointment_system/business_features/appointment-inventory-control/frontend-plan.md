# Frontend Plan: Appointment booking page

Project: `hospital_appointment_system`
Feature slug: `appointment-inventory-control`
Stage: `planned`

## Page Focus

- Page: `Appointment booking page`
- API: `POST /api/schedules`

## User Flow

- Administrators maintain departments, doctors, and doctor schedules.
- Patients search available appointment slots by department, doctor, and date.
- Hospital staff process check-in, visit status, no-show, cancellation, and slot release.

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- Booking is rejected when appointment slots are full.
