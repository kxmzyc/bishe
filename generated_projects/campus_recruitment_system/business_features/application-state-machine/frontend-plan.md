# Frontend Plan: Resume application page

Project: `campus_recruitment_system`
Feature slug: `application-state-machine`
Stage: `planned`

## Page Focus

- Page: `Resume application page`
- API: `POST /api/applications`

## User Flow

- Companies publish jobs with headcount, requirements, and application deadline.
- Students maintain resumes and apply for jobs; the system records application state.
- Companies screen resumes, schedule interviews, and issue acceptance or rejection results.

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- Students can apply to active jobs.
