# Frontend Plan: Academic warning page

Project: `student_score_system`
Feature slug: `academic-warning`
Stage: `planned`

## Page Focus

- Page: `Academic warning page`
- API: `GET /api/stat/score-warning`

## User Flow

- Teachers enter course scores and submit them for review.
- Academic staff review scores; approved scores become visible to students.
- The system summarizes GPA, ranking, and academic warnings by course, class, and term.

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- Low-score students appear in the warning list.
