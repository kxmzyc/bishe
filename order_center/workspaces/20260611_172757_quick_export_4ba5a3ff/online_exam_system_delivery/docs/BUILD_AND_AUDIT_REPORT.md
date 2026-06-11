# Build And Audit Report

        本文件汇总交付包中可读取的构建和审计信息，方便客户或交付方判断包是否完整。

        ## 包状态

        - 可运行源码包：是
        - 失败/不完整原因：无

        ## 关键文件检测

        - manifest.json: `manifest.json`
        - build_log.json: `build_log.json`
        - backend application.yml: `backend/src/main/resources/application.yml`
        - database init SQL: `backend/src/main/resources/db/init-db.sql`
        - database seed/demo SQL: `backend/src/main/resources/db/seed-data.sql`
        - frontend package.json: `frontend/package.json`

        ## build_log 摘要

        | 模块 | 状态 | 命令 | returncode | 备注 |
| --- | --- | --- | --- | --- |
| `backend` | success | `mvn.cmd clean compile -q` | 0 | Compiled after adding GET /api/stat/exam-score. |
| `frontend` | success | `npm run build` | 0 | - |
| `integration` | success | `-` | - | A seed admin user and one subject record were inserted for smoke testing. Credentials are not recorded. |
| `seed_data` | success | `-` | - | - |
| `frontend_fk` | success | `-` | - | - |
| `crud_smoke` | success | `-` | - | All three key tables passed create/update/detail/delete smoke tests through the frontend proxy. Deletes are logical deletes and removed rows are hidden from pag |
| `paper_compose_validation` | success | `-` | - | - |
| `exam_publish_lifecycle` | success | `-` | - | - |
| `score_statistics_dashboard` | success | `-` | - | - |
| `online_exam_business_codegen_v0` | success | `-` | - | - |
| `delivery_hardening` | success | `-` | - | - |
| `delivery_frontend_build` | success | `C:\Program Files\nodejs\npm.cmd run build` | 0 | - |

        ## pipeline 摘要

        ```json
        {}
        ```
