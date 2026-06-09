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
[OK] bishe_factory/backend_scaffold.py
[OK] bishe_factory/frontend_scaffold.py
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
[OK] 基于Vue3和Spring Boot的校园论坛系统: entities=10, mappers=10, controllers=10, build=success
[OK] 基于Vue3和Spring Boot的校园招聘管理系统: entities=13, mappers=13, controllers=13, build=success
[OK] 基于Vue3和Spring Boot的宿舍管理系统: entities=12, mappers=12, controllers=12, build=success
[OK] 基于Vue3和Spring Boot的医院预约挂号系统: entities=11, mappers=11, controllers=11, build=success
[OK] 基于Vue3和Spring Boot的图书借阅管理系统: entities=11, mappers=11, controllers=11, build=success
[OK] 基于Vue3和Spring Boot的高校失物招领平台: entities=11, mappers=11, controllers=11, build=success
[OK] 基于Vue3和Spring Boot的在线考试系统: entities=11, mappers=11, controllers=11, build=success
[OK] 基于Vue3和Spring Boot的学生成绩管理系统: entities=10, mappers=10, controllers=10, build=success
[OK] 基于Vue3和Spring Boot的外卖点餐系统: entities=11, mappers=11, controllers=11, build=success
[OK] 基于Vue3和Spring Boot的二手书交易系统: entities=11, mappers=11, controllers=11, build=success

## Generated Frontend Scaffolds
[WARN] 基于Vue3和Spring Boot的校园论坛系统: api_modules=10, views=1, tables=10, stage=skeleton, build=missing, missing=none
[WARN] 基于Vue3和Spring Boot的校园招聘管理系统: api_modules=13, views=1, tables=13, stage=skeleton, build=missing, missing=none
[WARN] 基于Vue3和Spring Boot的宿舍管理系统: api_modules=12, views=1, tables=12, stage=skeleton, build=missing, missing=none
[WARN] 基于Vue3和Spring Boot的医院预约挂号系统: api_modules=11, views=1, tables=11, stage=skeleton, build=missing, missing=none
[WARN] 基于Vue3和Spring Boot的图书借阅管理系统: api_modules=11, views=1, tables=11, stage=skeleton, build=missing, missing=none
[WARN] 基于Vue3和Spring Boot的高校失物招领平台: api_modules=11, views=1, tables=11, stage=skeleton, build=missing, missing=none
[OK] 基于Vue3和Spring Boot的在线考试系统: api_modules=11, views=12, tables=11, stage=crud, build=success, missing=none
[WARN] 基于Vue3和Spring Boot的学生成绩管理系统: api_modules=10, views=1, tables=10, stage=skeleton, build=missing, missing=none
[WARN] 基于Vue3和Spring Boot的外卖点餐系统: api_modules=11, views=1, tables=11, stage=skeleton, build=missing, missing=none
[WARN] 基于Vue3和Spring Boot的二手书交易系统: api_modules=11, views=1, tables=11, stage=skeleton, build=missing, missing=none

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
