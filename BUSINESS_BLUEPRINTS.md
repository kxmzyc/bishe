# Business Differentiation Blueprints

This document defines project-level business differentiation for the 10 generated graduation-design systems.

The goal is not to bypass plagiarism detection. The goal is to avoid shipping 10 template-only CRUD projects that differ only by table names. Future backend services, frontend pages, seed data, test cases, and thesis materials should use these blueprints as the next layer of input after `schema.json`.

## Rules

- Generic CRUD is only the base layer.
- Each project should implement at least 2-3 non-CRUD business features.
- Each project should have its own workflow, state transitions, statistics, and acceptance checks.
- Thesis materials should be written around the actual domain rules, not around a shared generic template.
- If a generator cannot implement a listed feature yet, keep it as backlog instead of pretending a generic CRUD page satisfies it.

## Summary

| Slug | Business Focus | Priority Pages |
| --- | --- | --- |
| `online_exam_system` | Paper composition, exam publishing, answer submission, grading, score analysis | Paper composition, exam publishing, student answer, score analysis |
| `takeout_order_system` | Menu publishing, cart, checkout, merchant acceptance, delivery state | Menu ordering, cart checkout, merchant order desk, order progress |
| `lost_found_platform` | Lost/found publishing, matching, claim review, campus location filters | Publish, matches, claim review, location filter |
| `dormitory_management_system` | Bed allocation, room transfer, repairs, visitors, hygiene scores | Bed allocation, transfer approval, repair ticket, hygiene dashboard |
| `used_book_trade_system` | Book listing, bargaining, order confirmation, handover, credit | Market, bargaining, order confirmation, user credit |
| `campus_forum_system` | Posts, comments, likes, reports, board governance, popularity | Feed, post detail, report desk, board management |
| `library_borrow_system` | Catalog copies, borrow, return, renew, overdue, reservation queue | Catalog search, borrow-return desk, reservation queue, overdue processing |
| `student_score_system` | Score entry, review, GPA, ranking, academic warning | Score entry, review, GPA ranking, warning |
| `campus_recruitment_system` | Companies, jobs, resumes, applications, interviews, decisions | Job marketplace, resume application, screening desk, interview scheduling |
| `hospital_appointment_system` | Departments, doctor schedules, appointment slots, check-in, queue | Doctor schedule, appointment booking, visit queue, slot statistics |

## Implementation Order

1. Use `business_blueprints.json` as the canonical machine-readable source.
2. Teach the frontend generator to create feature pages beyond table CRUD for one project at a time.
3. Teach the backend generator to create domain endpoints and service methods for the same feature.
4. Add seed data that demonstrates the feature, not just isolated table rows.
5. Add smoke tests for the listed acceptance checks.
6. Generate thesis material from the implemented feature set and test evidence.

## Current Recommended Next Target

Continue with `online_exam_system`, because it already has the most complete CRUD sample.

Recommended next features:

- Paper composition validation.
- Exam publishing lifecycle.
- Score statistics dashboard.

After those work end to end, use the same pattern to implement one differentiated feature for the remaining projects.
