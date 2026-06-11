# Backend Plan: Score review workflow: draft, pending review, approved, returned.

Project: `student_score_system`
Feature slug: `score-review-workflow`
Stage: `planned`

## API Focus

- `GET /api/stat/score-warning`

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

- Unapproved scores are hidden from students.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/student_score_system/docs/` after implementation.
