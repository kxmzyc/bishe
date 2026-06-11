# Frontend Plan: Doctor schedule page

Project: `hospital_appointment_system`
Feature slug: `doctor-schedule-conflict-validation`
Stage: `planned`

## Page Focus

- Page: `Doctor schedule page`
- API: `GET /api/appointments/available`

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

- Doctor schedules cannot overlap.
