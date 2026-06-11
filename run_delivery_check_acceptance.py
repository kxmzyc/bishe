from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from bishe_factory.config import ROOT_DIR
from bishe_factory.delivery_check import get_order_delivery_check
from bishe_factory.delivery_docs import GENERATED_RELATIVE_FILES
from bishe_factory.order_manager import create_delivery_order
from bishe_factory.project_exporter import create_quick_export


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _assert(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    normal = create_quick_export(
        {
            "project_slug": "online_exam_system",
            "customer_name": "交付验收脚本",
            "project_name": "在线考试管理系统",
            "contact": "local-acceptance",
            "notes": "delivery check acceptance",
        }
    )
    normal_check = get_order_delivery_check(str(normal["order_id"]))
    _assert(normal_check["runnable"], "normal quick export should be runnable")
    _assert(normal_check["docs_complete"], "normal quick export docs should be complete")
    _assert(not normal_check["missing_docs"], "normal quick export should not miss delivery docs")
    _assert(normal_check["expected_docs_count"] == len(GENERATED_RELATIVE_FILES), "expected docs count mismatch")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    failed_source = ROOT_DIR / "order_center" / "delivery_check_acceptance_sources" / f"failed-{stamp}"
    failed_source.mkdir(parents=True, exist_ok=True)
    (failed_source / "PIPELINE_FAILED.md").write_text(
        "# Pipeline Failed\n\nControlled failed package for delivery check acceptance.\n",
        encoding="utf-8",
    )
    failed_order = create_delivery_order(
        kind="delivery_check_failed_acceptance",
        title="Delivery check failed package acceptance",
        source_dir=failed_source,
        package_name=failed_source.name,
        status="failed",
        project_name="失败包验收样例",
        notes="controlled failed package for delivery check acceptance",
        metadata={"acceptance": "delivery_check"},
    )
    failed_check = get_order_delivery_check(str(failed_order["order_id"]))
    _assert(not failed_check["runnable"], "failed package should not be runnable")
    _assert(failed_check["docs_complete"], "failed package should still include delivery docs")
    _assert(failed_check["failure_reason"], "failed package should expose failure reason")

    backend_script = (
        ROOT_DIR
        / "order_center"
        / "workspaces"
        / str(failed_order["order_id"])
        / str(failed_order["package_name"])
        / "scripts"
        / "start-backend.bat"
    )
    script_text = backend_script.read_text(encoding="utf-8")
    _assert("mvn spring-boot:run" not in script_text, "failed package backend script must not start Maven")
    _assert("不是可运行源码包" in script_text, "failed package backend script should explain failed package")

    result = {
        "status": "success",
        "normal": {
            "export_id": normal["export_id"],
            "order_id": normal["order_id"],
            "zip_name": normal["order"]["zip_name"],
            "check": normal_check,
        },
        "failed": {
            "order_id": failed_order["order_id"],
            "zip_name": failed_order["zip_name"],
            "check": failed_check,
        },
    }
    _write_json(ROOT_DIR / "order_center" / "delivery_check_acceptance_summary.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
