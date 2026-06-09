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
        "bishe_factory/backend_scaffold.py",
        "bishe_factory/frontend_scaffold.py",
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
                and controller_count == table_count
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
                and api_module_count == table_count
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
