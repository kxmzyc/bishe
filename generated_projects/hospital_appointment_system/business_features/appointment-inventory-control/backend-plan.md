# Backend Plan: Appointment inventory control that occupies slots on booking and releases them on cancellation.

Project: `hospital_appointment_system`
Feature slug: `appointment-inventory-control`
Stage: `planned`

## API Focus

- `POST /api/schedules`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

- Administrators maintain departments, doctors, and doctor schedules.
- Patients search available appointment slots by department, doctor, and date.
- Hospital staff process check-in, visit status, no-show, cancellation, and slot release.

## Acceptance Target

- Booking is rejected when appointment slots are full.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/hospital_appointment_system/docs/` after implementation.
