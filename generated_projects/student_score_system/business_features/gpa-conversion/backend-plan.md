# Backend Plan: GPA conversion based on score range and course credit.

Project: `student_score_system`
Feature slug: `gpa-conversion`
Stage: `planned`

## API Focus

- `GET /api/stat/gpa`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

- Teachers enter course scores and submit them for review.
- Academic staff review scores; approved scores become visible to students.
- The system summarizes GPA, ranking, and academic warnings by course, class, and term.

## Acceptance Target

- GPA and class ranking can be calculated.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/student_score_system/docs/` after implementation.
