# Backend Plan: Paper composition validation for duplicate questions, question type quota, total score, and subject consistency.

Project: `online_exam_system`
Feature slug: `paper-composition-validation`
Stage: `planned`

## API Focus

- `POST /api/exam-paper/compose`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

- Teachers maintain subjects, questions, options, difficulty, score, and paper composition rules.
- Administrators publish exams with time windows, target classes, and eligible students.
- Students take exams, submit answers, and receive score records with answer details.

## Acceptance Target

- A paper can be created only when total score and question rules are valid.

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/online_exam_system/docs/` after implementation.
