# Frontend Plan: Score analysis page

Project: `online_exam_system`
Feature slug: `score-dashboard`
Stage: `planned`

## Page Focus

- Page: `Score analysis page`
- API: `GET /api/stat/exam-score`

## User Flow

- Teachers maintain subjects, questions, options, difficulty, score, and paper composition rules.
- Administrators publish exams with time windows, target classes, and eligible students.
- Students take exams, submit answers, and receive score records with answer details.

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- Submitted answers create score records and score statistics.
