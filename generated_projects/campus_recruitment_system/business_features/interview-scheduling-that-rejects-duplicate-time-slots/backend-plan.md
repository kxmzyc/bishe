# Backend Plan: Interview scheduling that rejects duplicate time slots for the same student.

Project: `campus_recruitment_system`
Feature slug: `interview-scheduling-that-rejects-duplicate-time-slots`
Stage: `planned`

## API Focus

- `POST /api/interviews/schedule`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

- Companies publish jobs with headcount, requirements, and application deadline.
- Students maintain resumes and apply for jobs; the system records application state.
- Companies screen resumes, schedule interviews, and issue acceptance or rejection results.

## Acceptance Target

- Conflicting interview time slots are rejected.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/campus_recruitment_system/docs/` after implementation.
