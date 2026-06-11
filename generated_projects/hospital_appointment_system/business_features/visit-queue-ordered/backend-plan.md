# Backend Plan: Visit queue ordered by appointment time and check-in status.

Project: `hospital_appointment_system`
Feature slug: `visit-queue-ordered`
Stage: `planned`

## API Focus

- `POST /api/appointments/{id}/check-in`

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

- Checked-in appointments enter the visit queue.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/hospital_appointment_system/docs/` after implementation.
