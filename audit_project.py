from __future__ import annotations

import json
import re
from pathlib import Path

from bishe_factory.asset_engine import ASSET_DIR
from bishe_factory.backend_scaffold import GENERATED_DIR
from bishe_factory.component_prompts import get_component_specs
from bishe_factory.config import ROOT_DIR, load_config
from bishe_factory.engine import OUTPUT_DIR
from bishe_factory.prompts import CLASSIC_TOPICS


def ok(label: str) -> str:
    return f"[OK] {label}"


def warn(label: str) -> str:
    return f"[WARN] {label}"


def fail(label: str) -> str:
    return f"[FAIL] {label}"


def safe_dir_name(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip()
    cleaned = re.sub(r"\s+", "", cleaned)
    return cleaned[:80] or "untitled"


def main() -> int:
    lines: list[str] = []
    failures = 0

    cfg = load_config()
    lines.append("# Bishe Factory Audit")
    lines.append("")
    lines.append(ok(f"model={cfg.model}, base_url={cfg.base_url}, concurrency={cfg.concurrency}"))
    lines.append(ok("API_KEY 已配置") if cfg.has_api_key else warn("API_KEY 未配置"))
    lines.append("")

    required_source = [
        "app.py",
        "run_batch.py",
        "run_assets.py",
        "run_single_asset.py",
        "run_parse_schema.py",
        "run_backend_scaffold.py",
        "run_backend_scaffold_all.py",
        "run_frontend_scaffold.py",
        "run_business_feature_scaffold.py",
        "run_business_feature_code_scaffold.py",
        "run_full_pipeline_remaining.py",
        "bishe_factory/backend_scaffold.py",
        "bishe_factory/frontend_scaffold.py",
        "bishe_factory/business_feature_scaffold.py",
        "bishe_factory/business_feature_code_scaffold.py",
        "bishe_factory/business_feature_codegen.py",
        "bishe_factory/config.py",
        "bishe_factory/engine.py",
        "bishe_factory/asset_engine.py",
        "bishe_factory/component_extractor.py",
        "bishe_factory/sql_parser.py",
        "bishe_factory/prompts.py",
        "bishe_factory/component_prompts.py",
        "web/index.html",
        "web/styles.css",
        "web/app.js",
        "business_blueprints.json",
        "BUSINESS_BLUEPRINTS.md",
    ]
    lines.append("## Source")
    for rel in required_source:
        path = ROOT_DIR / rel
        if path.exists() and path.stat().st_size > 0:
            lines.append(ok(rel))
        else:
            failures += 1
            lines.append(fail(rel))
    lines.append("")

    lines.append("## Project Outputs")
    for topic in CLASSIC_TOPICS:
        topic_dir = OUTPUT_DIR / safe_dir_name(topic)
        sql_path = topic_dir / "database.sql"
        backend_path = topic_dir / "backend_core.md"
        meta_path = topic_dir / "metadata.json"
        schema_path = topic_dir / "schema.json"
        if (
            not sql_path.exists()
            or not backend_path.exists()
            or not meta_path.exists()
            or not schema_path.exists()
        ):
            failures += 1
            lines.append(fail(f"{topic} 缺少核心产物"))
            continue
        sql = sql_path.read_text(encoding="utf-8-sig")
        backend = backend_path.read_text(encoding="utf-8-sig")
        meta = json.loads(meta_path.read_text(encoding="utf-8-sig"))
        schema = json.loads(schema_path.read_text(encoding="utf-8-sig"))
        table_count = len(re.findall(r"CREATE\s+TABLE", sql, flags=re.IGNORECASE))
        service_count = backend.count("class ")
        schema_table_count = len(schema.get("tables", []))
        schema_field_count = sum(len(table.get("fields", [])) for table in schema.get("tables", []))
        status = meta.get("status")
        if (
            table_count >= 8
            and service_count >= 2
            and status == "completed"
            and schema_table_count == table_count
            and schema_field_count >= table_count * 4
        ):
            lines.append(
                ok(
                    f"{topic}: tables={table_count}, schema_tables={schema_table_count}, "
                    f"fields={schema_field_count}, services={service_count}"
                )
            )
        else:
            failures += 1
            lines.append(
                fail(
                    f"{topic}: status={status}, tables={table_count}, "
                    f"schema_tables={schema_table_count}, fields={schema_field_count}, "
                    f"services={service_count}"
                )
            )
    lines.append("")

    lines.append("## Generated Backend Scaffolds")
    scaffold_count = 0
    if not GENERATED_DIR.exists():
        lines.append(warn("generated_projects 尚未生成"))
    else:
        manifest_paths = sorted(GENERATED_DIR.glob("*/manifest.json"))
        for manifest_path in manifest_paths:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
            project_dir = manifest_path.parent
            backend_dir = project_dir / "backend"
            if not backend_dir.exists():
                continue
            scaffold_count += 1
            table_count = int(manifest.get("tables", 0))
            entity_count = len(list((backend_dir / "src/main/java").rglob("entity/*.java")))
            mapper_count = len(list((backend_dir / "src/main/java").rglob("mapper/*Mapper.java")))
            controller_count = len(list((backend_dir / "src/main/java").rglob("controller/*Controller.java")))
            build_log_path = project_dir / "build_log.json"
            build_status = "missing"
            if build_log_path.exists():
                build_log = json.loads(build_log_path.read_text(encoding="utf-8-sig"))
                build_status = build_log.get("backend", {}).get("status", "unknown")

            structure_ok = (
                (backend_dir / "pom.xml").exists()
                and (backend_dir / "src/main/resources/application.yml").exists()
                and entity_count == table_count
                and mapper_count == table_count
                and controller_count >= table_count
            )
            summary = (
                f"{manifest.get('system_name', project_dir.name)}: entities={entity_count}, mappers={mapper_count}, "
                f"controllers={controller_count}, build={build_status}"
            )
            if structure_ok and build_status in {"success", "blocked"}:
                lines.append(ok(summary) if build_status == "success" else warn(summary))
            else:
                failures += 1
                lines.append(fail(summary))
        if scaffold_count == 0:
            lines.append(warn("尚未发现后端脚手架产物"))
    lines.append("")

    lines.append("## Generated Frontend Scaffolds")
    frontend_count = 0
    if not GENERATED_DIR.exists():
        lines.append(warn("generated_projects 尚未生成"))
    else:
        manifest_paths = sorted(GENERATED_DIR.glob("*/manifest.json"))
        for manifest_path in manifest_paths:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
            project_dir = manifest_path.parent
            frontend_dir = project_dir / "frontend"
            if not frontend_dir.exists():
                continue
            frontend_count += 1
            table_count = int(manifest.get("tables", 0))
            api_module_count = len(list((frontend_dir / "src/api/modules").glob("*.ts")))
            view_count = len(list((frontend_dir / "src/views").glob("*View.vue")))
            build_log_path = project_dir / "build_log.json"
            build_status = "missing"
            if build_log_path.exists():
                build_log = json.loads(build_log_path.read_text(encoding="utf-8-sig"))
                build_status = build_log.get("frontend", {}).get("status", "missing")
                if build_status == "missing":
                    pipeline_status = (
                        build_log.get("full_pipeline_remaining_v0", {})
                        .get("steps", {})
                        .get("frontend_build_after_codegen", {})
                        .get("status")
                    )
                    if pipeline_status:
                        build_status = pipeline_status
            required_frontend_files = [
                "package.json",
                "index.html",
                "vite.config.ts",
                "tsconfig.json",
                "src/main.ts",
                "src/App.vue",
                "src/router/index.ts",
                "src/api/request.ts",
                "src/views/DashboardView.vue",
                "src/styles/base.css",
            ]
            missing_files = [
                rel for rel in required_frontend_files if not (frontend_dir / rel).exists()
            ]
            manifest_has_frontend = bool(manifest.get("frontend_dir")) and bool(
                manifest.get("frontend_stack")
            )
            frontend_stage = str(manifest.get("frontend_stage") or "skeleton")
            has_crud_views = view_count >= table_count + 1
            structure_ok = (
                not missing_files
                and manifest_has_frontend
                and api_module_count >= table_count
                and (frontend_stage != "crud" or has_crud_views)
            )
            summary = (
                f"{manifest.get('system_name', project_dir.name)}: api_modules={api_module_count}, "
                f"views={view_count}, tables={table_count}, stage={frontend_stage}, build={build_status}, "
                f"missing={missing_files or 'none'}"
            )
            if structure_ok:
                lines.append(ok(summary) if has_crud_views else warn(summary))
            else:
                failures += 1
                lines.append(fail(summary))
        if frontend_count == 0:
            lines.append(warn("尚未发现前端脚手架产物"))
    lines.append("")

    lines.append("## Business Differentiation Blueprints")
    blueprint_path = ROOT_DIR / "business_blueprints.json"
    if not blueprint_path.exists():
        failures += 1
        lines.append(fail("business_blueprints.json missing"))
    else:
        blueprints = json.loads(blueprint_path.read_text(encoding="utf-8-sig"))
        projects = blueprints.get("projects", {})
        manifest_slugs = {
            manifest_path.parent.name
            for manifest_path in sorted(GENERATED_DIR.glob("*/manifest.json"))
        }
        expected_slugs = {
            "online_exam_system",
            "takeout_order_system",
            "lost_found_platform",
            "dormitory_management_system",
            "used_book_trade_system",
            "campus_forum_system",
            "library_borrow_system",
            "student_score_system",
            "campus_recruitment_system",
            "hospital_appointment_system",
        }
        missing_slugs = sorted(expected_slugs - set(projects))
        extra_slugs = sorted(set(projects) - expected_slugs)
        manifest_missing = sorted(manifest_slugs - set(projects))
        if missing_slugs or extra_slugs or manifest_missing:
            failures += 1
            lines.append(
                fail(
                    "blueprint slug mismatch: "
                    f"missing={missing_slugs or 'none'}, extra={extra_slugs or 'none'}, "
                    f"manifest_missing={manifest_missing or 'none'}"
                )
            )
        else:
            lines.append(ok(f"project blueprints={len(projects)}"))

        required_list_fields = [
            "business_flows",
            "non_crud_features",
            "frontend_pages",
            "api_focus",
            "thesis_angles",
            "acceptance_checks",
        ]
        for slug in sorted(projects):
            item = projects[slug]
            missing_fields = [
                field
                for field in ["system_name", "differentiation_goal", *required_list_fields]
                if not item.get(field)
            ]
            short_lists = [
                field
                for field in required_list_fields
                if not isinstance(item.get(field), list) or len(item.get(field, [])) < 3
            ]
            if missing_fields or short_lists:
                failures += 1
                lines.append(
                    fail(
                        f"{slug}: missing_fields={missing_fields or 'none'}, "
                        f"short_lists={short_lists or 'none'}"
                    )
                )
            else:
                lines.append(
                    ok(
                        f"{slug}: flows={len(item['business_flows'])}, "
                        f"non_crud={len(item['non_crud_features'])}, "
                        f"pages={len(item['frontend_pages'])}, checks={len(item['acceptance_checks'])}"
                    )
                )
    lines.append("")

    lines.append("## Business Feature Scaffold Plans")
    required_plan_files = [
        "feature-plan.json",
        "backend-plan.md",
        "frontend-plan.md",
        "smoke-plan.json",
        "audit-plan.md",
    ]
    required_feature_plan_fields = [
        "project_slug",
        "slug",
        "api_focus",
        "frontend_page",
        "acceptance_check",
    ]
    online_exam_dir = GENERATED_DIR / "online_exam_system"
    feature_root = online_exam_dir / "business_features"
    manifest_path = online_exam_dir / "manifest.json"
    if not blueprint_path.exists():
        failures += 1
        lines.append(fail("online_exam_system: cannot audit feature plans without business_blueprints.json"))
    elif not feature_root.exists():
        failures += 1
        lines.append(fail("online_exam_system: business_features directory missing"))
    else:
        blueprints = json.loads(blueprint_path.read_text(encoding="utf-8-sig"))
        online_blueprint = blueprints.get("projects", {}).get("online_exam_system", {})
        expected_feature_count = len(online_blueprint.get("non_crud_features", []))
        feature_dirs = sorted(path for path in feature_root.iterdir() if path.is_dir())
        manifest_features: list[dict[str, object]] = []
        manifest_stage = "missing"
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
            scaffold_state = manifest.get("business_feature_scaffold", {})
            if isinstance(scaffold_state, dict):
                manifest_stage = str(scaffold_state.get("stage") or "missing")
                raw_features = scaffold_state.get("features", [])
                if isinstance(raw_features, list):
                    manifest_features = [item for item in raw_features if isinstance(item, dict)]
        manifest_slugs = {str(item.get("slug")) for item in manifest_features}

        if expected_feature_count and len(feature_dirs) < expected_feature_count:
            failures += 1
            lines.append(
                fail(
                    "online_exam_system: "
                    f"planned_features={len(feature_dirs)}, expected={expected_feature_count}"
                )
            )

        if manifest_stage != "planned" or len(manifest_features) < len(feature_dirs):
            failures += 1
            lines.append(
                fail(
                    "online_exam_system manifest business_feature_scaffold: "
                    f"stage={manifest_stage}, features={len(manifest_features)}"
                )
            )
        else:
            lines.append(
                ok(
                    "online_exam_system manifest business_feature_scaffold: "
                    f"stage={manifest_stage}, features={len(manifest_features)}"
                )
            )

        for feature_dir in feature_dirs:
            missing_files = [rel for rel in required_plan_files if not (feature_dir / rel).exists()]
            feature_plan_path = feature_dir / "feature-plan.json"
            missing_fields: list[str] = []
            plan_slug = feature_dir.name
            plan_project = ""
            if feature_plan_path.exists():
                feature_plan = json.loads(feature_plan_path.read_text(encoding="utf-8-sig"))
                missing_fields = [
                    field
                    for field in required_feature_plan_fields
                    if not feature_plan.get(field)
                ]
                plan_slug = str(feature_plan.get("slug") or feature_dir.name)
                plan_project = str(feature_plan.get("project_slug") or "")
                if plan_project != "online_exam_system":
                    missing_fields.append("project_slug=online_exam_system")
                if plan_slug != feature_dir.name:
                    missing_fields.append("slug matches directory")
            else:
                missing_fields = required_feature_plan_fields[:]

            in_manifest = plan_slug in manifest_slugs
            summary = (
                f"online_exam_system/{feature_dir.name}: missing={missing_files or 'none'}, "
                f"missing_fields={missing_fields or 'none'}, manifest={in_manifest}"
            )
            if not missing_files and not missing_fields and in_manifest:
                lines.append(ok(summary))
            else:
                failures += 1
                lines.append(fail(summary))
    lines.append("")

    lines.append("## Business Feature Code Scaffolds")
    code_feature_slug = "paper-composition-validation"
    code_dir = feature_root / code_feature_slug / "code_scaffold"
    required_code_files = [
        "code-scaffold.json",
        "README.md",
        "backend/PaperCompositionValidationRequest.java",
        "backend/PaperCompositionValidationResult.java",
        "backend/PaperCompositionValidationService.java",
        "backend/PaperCompositionValidationController.java",
        "frontend/paper_composition_validation.ts",
        "frontend/PaperCompositionValidationView.vue",
        "frontend/route-snippet.ts",
        "smoke/smoke-template.json",
    ]
    if not code_dir.exists():
        failures += 1
        lines.append(fail(f"online_exam_system/{code_feature_slug}: code_scaffold missing"))
    else:
        missing_code_files = [rel for rel in required_code_files if not (code_dir / rel).exists()]
        summary_path = code_dir / "code-scaffold.json"
        summary_missing_fields: list[str] = []
        summary_files_ok = False
        if summary_path.exists():
            code_summary = json.loads(summary_path.read_text(encoding="utf-8-sig"))
            summary_missing_fields = [
                field
                for field in [
                    "project_slug",
                    "feature_slug",
                    "api_focus",
                    "frontend_page",
                    "acceptance_check",
                    "files",
                ]
                if not code_summary.get(field)
            ]
            summary_files = code_summary.get("files", [])
            summary_files_ok = isinstance(summary_files, list) and all(
                rel in summary_files for rel in required_code_files
            )
            if code_summary.get("stage") != "code_skeleton":
                summary_missing_fields.append("stage=code_skeleton")
            if code_summary.get("integration_mode") != "template_only":
                summary_missing_fields.append("integration_mode=template_only")
        else:
            summary_missing_fields = ["code-scaffold.json"]

        manifest_code_features: list[dict[str, object]] = []
        manifest_code_stage = "missing"
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
            code_state = manifest.get("business_feature_code_scaffold", {})
            if isinstance(code_state, dict):
                manifest_code_stage = str(code_state.get("stage") or "missing")
                raw_code_features = code_state.get("features", [])
                if isinstance(raw_code_features, list):
                    manifest_code_features = [
                        item for item in raw_code_features if isinstance(item, dict)
                    ]
        manifest_has_code_feature = any(
            item.get("slug") == code_feature_slug for item in manifest_code_features
        )
        code_summary_text = (
            f"online_exam_system/{code_feature_slug}: missing={missing_code_files or 'none'}, "
            f"missing_fields={summary_missing_fields or 'none'}, "
            f"summary_files={summary_files_ok}, manifest_stage={manifest_code_stage}, "
            f"manifest={manifest_has_code_feature}"
        )
        if (
            not missing_code_files
            and not summary_missing_fields
            and summary_files_ok
            and manifest_code_stage == "code_skeleton"
            and manifest_has_code_feature
        ):
            lines.append(ok(code_summary_text))
        else:
            failures += 1
            lines.append(fail(code_summary_text))
    lines.append("")

    lines.append("## Business Feature Samples")
    online_exam_dir = GENERATED_DIR / "online_exam_system"
    compose_backend_files = [
        "backend/src/main/java/com/bishefactory/generated/backend/dto/ComposeExamPaperRequest.java",
        "backend/src/main/java/com/bishefactory/generated/backend/dto/ComposeExamPaperResult.java",
    ]
    compose_frontend_files = [
        "frontend/src/views/PaperComposeView.vue",
    ]
    compose_missing = [
        rel
        for rel in [*compose_backend_files, *compose_frontend_files]
        if not (online_exam_dir / rel).exists()
    ]
    compose_controller = online_exam_dir / "backend/src/main/java/com/bishefactory/generated/backend/controller/ExamPaperController.java"
    compose_service = online_exam_dir / "backend/src/main/java/com/bishefactory/generated/backend/service/impl/ExamPaperServiceImpl.java"
    compose_router = online_exam_dir / "frontend/src/router/index.ts"
    compose_api = online_exam_dir / "frontend/src/api/modules/exam_paper.ts"
    compose_smoke_path = online_exam_dir / "docs/paper-compose-smoke.json"
    compose_build_log_path = online_exam_dir / "build_log.json"
    compose_checks = {
        "controller_endpoint": compose_controller.exists()
        and "/compose" in compose_controller.read_text(encoding="utf-8-sig"),
        "service_validation": compose_service.exists()
        and "duplicateQuestionIds" in compose_service.read_text(encoding="utf-8-sig")
        and "getTypeQuotas" in compose_service.read_text(encoding="utf-8-sig")
        and "getExpectedTotalScore" in compose_service.read_text(encoding="utf-8-sig"),
        "frontend_route": compose_router.exists()
        and "PaperComposeView" in compose_router.read_text(encoding="utf-8-sig"),
        "frontend_api": compose_api.exists()
        and "/compose" in compose_api.read_text(encoding="utf-8-sig"),
    }
    if compose_smoke_path.exists():
        compose_smoke = json.loads(compose_smoke_path.read_text(encoding="utf-8-sig"))
        compose_acceptance = compose_smoke.get("acceptance", {})
    else:
        compose_acceptance = {}
    if compose_build_log_path.exists():
        compose_build_log = json.loads(compose_build_log_path.read_text(encoding="utf-8-sig"))
        compose_status = compose_build_log.get("paper_compose_validation", {}).get("status", "missing")
    else:
        compose_status = "missing"
    compose_ok = (
        not compose_missing
        and all(compose_checks.values())
        and compose_status == "success"
        and all(
            compose_acceptance.get(key) is True
            for key in [
                "duplicate_question_rejected",
                "subject_mismatch_rejected",
                "total_score_mismatch_rejected",
                "type_quota_mismatch_rejected",
                "valid_paper_created",
            ]
        )
    )
    compose_summary = (
        "online_exam_system Paper composition validation: "
        f"status={compose_status}, missing={compose_missing or 'none'}, "
        f"checks={compose_checks}, acceptance={compose_acceptance or 'missing'}"
    )
    if compose_ok:
        lines.append(ok(compose_summary))
    else:
        failures += 1
        lines.append(fail(compose_summary))

    publish_backend_files = [
        "backend/src/main/java/com/bishefactory/generated/backend/dto/PublishExamRequest.java",
        "backend/src/main/java/com/bishefactory/generated/backend/dto/PublishExamResult.java",
    ]
    publish_frontend_files = [
        "frontend/src/views/ExamPublishView.vue",
    ]
    publish_missing = [
        rel
        for rel in [*publish_backend_files, *publish_frontend_files]
        if not (online_exam_dir / rel).exists()
    ]
    publish_controller = online_exam_dir / "backend/src/main/java/com/bishefactory/generated/backend/controller/ExamController.java"
    publish_service = online_exam_dir / "backend/src/main/java/com/bishefactory/generated/backend/service/impl/ExamServiceImpl.java"
    publish_router = online_exam_dir / "frontend/src/router/index.ts"
    publish_api = online_exam_dir / "frontend/src/api/modules/exam.ts"
    publish_smoke_path = online_exam_dir / "docs/exam-publish-smoke.json"
    publish_build_log_path = online_exam_dir / "build_log.json"
    publish_checks = {
        "controller_endpoint": publish_controller.exists()
        and "/publish" in publish_controller.read_text(encoding="utf-8-sig"),
        "service_validation": publish_service.exists()
        and "getStartTime" in publish_service.read_text(encoding="utf-8-sig")
        and "getClassIds" in publish_service.read_text(encoding="utf-8-sig")
        and "findDuplicates" in publish_service.read_text(encoding="utf-8-sig"),
        "frontend_route": publish_router.exists()
        and "ExamPublishView" in publish_router.read_text(encoding="utf-8-sig"),
        "frontend_api": publish_api.exists()
        and "/publish" in publish_api.read_text(encoding="utf-8-sig"),
    }
    if publish_smoke_path.exists():
        publish_smoke = json.loads(publish_smoke_path.read_text(encoding="utf-8-sig"))
        publish_acceptance = publish_smoke.get("acceptance", {})
    else:
        publish_acceptance = {}
    if publish_build_log_path.exists():
        publish_build_log = json.loads(publish_build_log_path.read_text(encoding="utf-8-sig"))
        publish_status = publish_build_log.get("exam_publish_lifecycle", {}).get("status", "missing")
    else:
        publish_status = "missing"
    publish_ok = (
        not publish_missing
        and all(publish_checks.values())
        and publish_status == "success"
        and all(
            publish_acceptance.get(key) is True
            for key in [
                "paper_missing_rejected",
                "disabled_paper_rejected",
                "invalid_time_window_rejected",
                "empty_target_rejected",
                "duplicate_student_rejected",
                "valid_exam_published",
            ]
        )
    )
    publish_summary = (
        "online_exam_system Exam publishing lifecycle: "
        f"status={publish_status}, missing={publish_missing or 'none'}, "
        f"checks={publish_checks}, acceptance={publish_acceptance or 'missing'}"
    )
    if publish_ok:
        lines.append(ok(publish_summary))
    else:
        failures += 1
        lines.append(fail(publish_summary))

    score_backend_files = [
        "backend/src/main/java/com/bishefactory/generated/backend/dto/ExamScoreStatResult.java",
        "backend/src/main/java/com/bishefactory/generated/backend/service/ScoreStatService.java",
        "backend/src/main/java/com/bishefactory/generated/backend/service/impl/ScoreStatServiceImpl.java",
        "backend/src/main/java/com/bishefactory/generated/backend/controller/StatController.java",
    ]
    score_frontend_files = [
        "frontend/src/api/modules/stat.ts",
        "frontend/src/views/ScoreStatView.vue",
    ]
    score_missing = [
        rel
        for rel in [*score_backend_files, *score_frontend_files]
        if not (online_exam_dir / rel).exists()
    ]
    score_controller = online_exam_dir / "backend/src/main/java/com/bishefactory/generated/backend/controller/StatController.java"
    score_service = online_exam_dir / "backend/src/main/java/com/bishefactory/generated/backend/service/impl/ScoreStatServiceImpl.java"
    score_router = online_exam_dir / "frontend/src/router/index.ts"
    score_api = online_exam_dir / "frontend/src/api/modules/stat.ts"
    score_smoke_path = online_exam_dir / "docs/score-stat-smoke.json"
    score_build_log_path = online_exam_dir / "build_log.json"
    score_checks = {
        "controller_endpoint": score_controller.exists()
        and "/exam-score" in score_controller.read_text(encoding="utf-8-sig"),
        "service_aggregation": score_service.exists()
        and "setAssignedStudentCount" in score_service.read_text(encoding="utf-8-sig")
        and "passRate" in score_service.read_text(encoding="utf-8-sig")
        and "buildClassItems" in score_service.read_text(encoding="utf-8-sig"),
        "frontend_route": score_router.exists()
        and "ScoreStatView" in score_router.read_text(encoding="utf-8-sig"),
        "frontend_api": score_api.exists()
        and "/exam-score" in score_api.read_text(encoding="utf-8-sig"),
    }
    if score_smoke_path.exists():
        score_smoke = json.loads(score_smoke_path.read_text(encoding="utf-8-sig"))
        score_acceptance = score_smoke.get("acceptance", {})
    else:
        score_acceptance = {}
    if score_build_log_path.exists():
        score_build_log = json.loads(score_build_log_path.read_text(encoding="utf-8-sig"))
        score_status = score_build_log.get("score_statistics_dashboard", {}).get("status", "missing")
    else:
        score_status = "missing"
    score_ok = (
        not score_missing
        and all(score_checks.values())
        and score_status == "success"
        and all(
            score_acceptance.get(key) is True
            for key in [
                "overall_stats_returned",
                "assigned_students_counted",
                "submitted_students_counted",
                "average_score_calculated",
                "highest_score_calculated",
                "pass_rate_calculated",
                "exam_filter_works",
                "class_dimension_returned",
                "empty_filter_returns_zero",
            ]
        )
    )
    score_summary = (
        "online_exam_system Score statistics dashboard: "
        f"status={score_status}, missing={score_missing or 'none'}, "
        f"checks={score_checks}, acceptance={score_acceptance or 'missing'}"
    )
    if score_ok:
        lines.append(ok(score_summary))
    else:
        failures += 1
        lines.append(fail(score_summary))
    lines.append("")

    lines.append("## Component Library")
    specs = get_component_specs()
    if not ASSET_DIR.exists():
        lines.append(warn("component_library 尚未生成"))
    for spec in specs:
        asset_dir = ASSET_DIR / str(spec["slug"])
        artifact_path = asset_dir / "artifact.md"
        meta_path = asset_dir / "metadata.json"
        code_blocks_path = asset_dir / "code_blocks.json"
        if not artifact_path.exists() or not meta_path.exists():
            failures += 1
            lines.append(fail(f"{spec['name']} 缺少 artifact.md 或 metadata.json"))
            continue

        artifact = artifact_path.read_text(encoding="utf-8-sig")
        meta = json.loads(meta_path.read_text(encoding="utf-8-sig"))
        missing = [
            keyword
            for keyword in spec["requirements"]
            if str(keyword).lower() not in artifact.lower()
        ]

        code_block_summary = "code_blocks=missing"
        code_blocks_ok = False
        if code_blocks_path.exists():
            code_blocks = json.loads(code_blocks_path.read_text(encoding="utf-8-sig"))
            class_count = len(code_blocks.get("classes", []))
            xml_count = len(code_blocks.get("xmls", []))
            yaml_count = len(code_blocks.get("yamls", []))
            snippet_count = len(code_blocks.get("snippets", []))
            code_block_summary = (
                f"classes={class_count}, xmls={xml_count}, "
                f"yamls={yaml_count}, snippets={snippet_count}"
            )
            code_blocks_ok = class_count > 0 or str(spec["slug"]) in {
                "faker_test_data_generator",
                "thesis_document_pack",
            }

        if meta.get("status") == "completed" and not missing and code_blocks_ok:
            lines.append(ok(f"{spec['name']}: size={len(artifact)}, {code_block_summary}"))
        else:
            failures += 1
            lines.append(
                fail(
                    f"{spec['name']}: status={meta.get('status')}, "
                    f"missing={missing}, {code_block_summary}"
                )
            )
    lines.append("")

    if failures:
        lines.append(f"Result: {failures} issue(s)")
    else:
        lines.append("Result: all checks passed")

    report = "\n".join(lines) + "\n"
    (ROOT_DIR / "AUDIT.md").write_text(report, encoding="utf-8")
    print(report)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
