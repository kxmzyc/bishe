# Bishe Factory Audit

[OK] model=gpt-5.5, base_url=https://xunsuan.online, concurrency=3
[OK] API_KEY 已配置

## Source
[OK] app.py
[OK] run_batch.py
[OK] run_assets.py
[OK] run_single_asset.py
[OK] run_parse_schema.py
[OK] run_backend_scaffold.py
[OK] run_backend_scaffold_all.py
[OK] run_frontend_scaffold.py
[OK] run_business_feature_scaffold.py
[OK] run_business_feature_code_scaffold.py
[OK] run_full_pipeline_remaining.py
[OK] bishe_factory/backend_scaffold.py
[OK] bishe_factory/frontend_scaffold.py
[OK] bishe_factory/business_feature_scaffold.py
[OK] bishe_factory/business_feature_code_scaffold.py
[OK] bishe_factory/business_feature_codegen.py
[OK] bishe_factory/config.py
[OK] bishe_factory/engine.py
[OK] bishe_factory/asset_engine.py
[OK] bishe_factory/component_extractor.py
[OK] bishe_factory/sql_parser.py
[OK] bishe_factory/prompts.py
[OK] bishe_factory/component_prompts.py
[OK] web/index.html
[OK] web/styles.css
[OK] web/app.js
[OK] business_blueprints.json
[OK] BUSINESS_BLUEPRINTS.md

## Project Outputs
[OK] 基于Vue3和Spring Boot的在线考试系统: tables=11, schema_tables=11, fields=131, services=2
[OK] 基于Vue3和Spring Boot的外卖点餐系统: tables=11, schema_tables=11, fields=167, services=2
[OK] 基于Vue3和Spring Boot的高校失物招领平台: tables=11, schema_tables=11, fields=138, services=2
[OK] 基于Vue3和Spring Boot的宿舍管理系统: tables=12, schema_tables=12, fields=142, services=2
[OK] 基于Vue3和Spring Boot的二手书交易系统: tables=11, schema_tables=11, fields=133, services=2
[OK] 基于Vue3和Spring Boot的校园论坛系统: tables=10, schema_tables=10, fields=116, services=2
[OK] 基于Vue3和Spring Boot的图书借阅管理系统: tables=11, schema_tables=11, fields=121, services=2
[OK] 基于Vue3和Spring Boot的学生成绩管理系统: tables=10, schema_tables=10, fields=121, services=2
[OK] 基于Vue3和Spring Boot的校园招聘管理系统: tables=13, schema_tables=13, fields=182, services=2
[OK] 基于Vue3和Spring Boot的医院预约挂号系统: tables=11, schema_tables=11, fields=158, services=2

## Generated Backend Scaffolds
[OK] 基于Vue3和Spring Boot的校园论坛系统: entities=10, mappers=10, controllers=13, build=success
[OK] 基于Vue3和Spring Boot的校园招聘管理系统: entities=13, mappers=13, controllers=16, build=success
[OK] 基于Vue3和Spring Boot的宿舍管理系统: entities=12, mappers=12, controllers=15, build=success
[OK] 基于Vue3和Spring Boot的医院预约挂号系统: entities=11, mappers=11, controllers=14, build=success
[OK] 基于Vue3和Spring Boot的图书借阅管理系统: entities=11, mappers=11, controllers=14, build=success
[OK] 基于Vue3和Spring Boot的高校失物招领平台: entities=11, mappers=11, controllers=14, build=success
[OK] 基于Vue3和Spring Boot的在线考试系统: entities=11, mappers=11, controllers=12, build=success
[OK] 基于Vue3和Spring Boot的学生成绩管理系统: entities=10, mappers=10, controllers=13, build=success
[OK] 基于Vue3和Spring Boot的外卖点餐系统: entities=11, mappers=11, controllers=14, build=success
[OK] 基于Vue3和Spring Boot的二手书交易系统: entities=11, mappers=11, controllers=14, build=success

## Generated Frontend Scaffolds
[OK] 基于Vue3和Spring Boot的校园论坛系统: api_modules=13, views=14, tables=10, stage=crud, build=success, missing=none
[OK] 基于Vue3和Spring Boot的校园招聘管理系统: api_modules=16, views=17, tables=13, stage=crud, build=success, missing=none
[OK] 基于Vue3和Spring Boot的宿舍管理系统: api_modules=15, views=16, tables=12, stage=crud, build=success, missing=none
[OK] 基于Vue3和Spring Boot的医院预约挂号系统: api_modules=14, views=15, tables=11, stage=crud, build=success, missing=none
[OK] 基于Vue3和Spring Boot的图书借阅管理系统: api_modules=14, views=15, tables=11, stage=crud, build=success, missing=none
[OK] 基于Vue3和Spring Boot的高校失物招领平台: api_modules=14, views=15, tables=11, stage=crud, build=success, missing=none
[OK] 基于Vue3和Spring Boot的在线考试系统: api_modules=12, views=15, tables=11, stage=crud, build=success, missing=none
[OK] 基于Vue3和Spring Boot的学生成绩管理系统: api_modules=13, views=14, tables=10, stage=crud, build=success, missing=none
[OK] 基于Vue3和Spring Boot的外卖点餐系统: api_modules=14, views=15, tables=11, stage=crud, build=success, missing=none
[OK] 基于Vue3和Spring Boot的二手书交易系统: api_modules=14, views=15, tables=11, stage=crud, build=success, missing=none

## Business Differentiation Blueprints
[OK] project blueprints=10
[OK] campus_forum_system: flows=3, non_crud=3, pages=4, checks=3
[OK] campus_recruitment_system: flows=3, non_crud=3, pages=4, checks=3
[OK] dormitory_management_system: flows=3, non_crud=3, pages=4, checks=3
[OK] hospital_appointment_system: flows=3, non_crud=3, pages=4, checks=3
[OK] library_borrow_system: flows=3, non_crud=3, pages=4, checks=3
[OK] lost_found_platform: flows=3, non_crud=3, pages=4, checks=3
[OK] online_exam_system: flows=3, non_crud=3, pages=4, checks=3
[OK] student_score_system: flows=3, non_crud=3, pages=4, checks=3
[OK] takeout_order_system: flows=3, non_crud=3, pages=4, checks=3
[OK] used_book_trade_system: flows=3, non_crud=3, pages=4, checks=3

## Business Feature Scaffold Plans
[OK] online_exam_system manifest business_feature_scaffold: stage=planned, features=3
[OK] online_exam_system/exam-lifecycle-states: missing=none, missing_fields=none, manifest=True
[OK] online_exam_system/paper-composition-validation: missing=none, missing_fields=none, manifest=True
[OK] online_exam_system/score-dashboard: missing=none, missing_fields=none, manifest=True

## Business Feature Code Scaffolds
[OK] online_exam_system/paper-composition-validation: missing=none, missing_fields=none, summary_files=True, manifest_stage=code_skeleton, manifest=True

## Business Feature Samples
[OK] online_exam_system Paper composition validation: status=success, missing=none, checks={'controller_endpoint': True, 'service_validation': True, 'frontend_route': True, 'frontend_api': True}, acceptance={'duplicate_question_rejected': True, 'subject_mismatch_rejected': True, 'total_score_mismatch_rejected': True, 'type_quota_mismatch_rejected': True, 'valid_paper_created': True}
[OK] online_exam_system Exam publishing lifecycle: status=success, missing=none, checks={'controller_endpoint': True, 'service_validation': True, 'frontend_route': True, 'frontend_api': True}, acceptance={'paper_missing_rejected': True, 'disabled_paper_rejected': True, 'invalid_time_window_rejected': True, 'empty_target_rejected': True, 'duplicate_student_rejected': True, 'valid_exam_published': True}
[OK] online_exam_system Score statistics dashboard: status=success, missing=none, checks={'controller_endpoint': True, 'service_aggregation': True, 'frontend_route': True, 'frontend_api': True}, acceptance={'overall_stats_returned': True, 'assigned_students_counted': True, 'submitted_students_counted': True, 'average_score_calculated': True, 'highest_score_calculated': True, 'pass_rate_calculated': True, 'exam_filter_works': True, 'class_dimension_returned': True, 'empty_filter_returns_zero': True}

## Component Library
[OK] S3/R2 通用文件上传组件: size=33080, classes=15, xmls=1, yamls=2, snippets=5
[OK] JWT 全局鉴权模块: size=26493, classes=12, xmls=1, yamls=2, snippets=17
[OK] Redis 分布式缓存切面: size=13959, classes=4, xmls=2, yamls=1, snippets=7
[OK] 统一返回与异常分页组件: size=24343, classes=8, xmls=2, yamls=1, snippets=11
[OK] RBAC 权限模块: size=33227, classes=21, xmls=0, yamls=1, snippets=5
[OK] Excel 导入导出组件: size=27184, classes=10, xmls=1, yamls=0, snippets=2
[OK] 测试数据生成器: size=25313, classes=0, xmls=0, yamls=0, snippets=13
[OK] 毕设论文文档生成包: size=19570, classes=0, xmls=0, yamls=0, snippets=23

Result: all checks passed
