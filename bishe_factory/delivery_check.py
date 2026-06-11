from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from typing import Any

from bishe_factory.config import ROOT_DIR
from bishe_factory.delivery_docs import GENERATED_RELATIVE_FILES
from bishe_factory.order_manager import ORDER_PACKAGE_DIR, ORDER_WORK_DIR, get_order


REQUIRED_RUNTIME_FILES = [
    "backend/pom.xml",
    "backend/src/main/resources/application.yml",
    "backend/src/main/resources/db/init-db.sql",
    "frontend/package.json",
]

OPTIONAL_SEED_FILES = [
    "backend/src/main/resources/db/seed-data.sql",
    "backend/src/main/resources/db/demo-seed.sql",
]


def _safe_slug(value: str, fallback: str = "order") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "-", value.strip())
    cleaned = cleaned.strip(".-")[:100]
    return cleaned or fallback


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {}


def _module_status(build_log: dict[str, Any], module: str) -> str:
    value = build_log.get(module)
    if isinstance(value, dict):
        return str(value.get("status") or "missing")
    return "missing"


def _failure_reason(order: dict[str, Any], missing_runtime: list[str], missing_docs: list[str]) -> str:
    docs = order.get("delivery_docs") if isinstance(order.get("delivery_docs"), dict) else {}
    critical = docs.get("critical_missing") if isinstance(docs, dict) else None
    reasons: list[str] = []
    if str(order.get("status") or "").lower() == "failed":
        reasons.append("订单状态为 failed")
    if critical:
        reasons.append("；".join(str(item) for item in critical))
    elif missing_runtime:
        reasons.append("缺少运行文件：" + "、".join(missing_runtime[:4]))
    if missing_docs:
        reasons.append("缺少交付文档：" + "、".join(missing_docs[:4]))
    return "；".join(reasons) if reasons else ""


def _workspace_check(order: dict[str, Any]) -> dict[str, Any] | None:
    order_id = str(order.get("order_id") or "")
    package_name = str(order.get("package_name") or "")
    if not order_id or not package_name:
        return None
    safe_order_id = _safe_slug(order_id)
    safe_package_name = _safe_slug(package_name, "delivery")
    if safe_order_id != order_id or safe_package_name != package_name:
        return None

    package_root = (ORDER_WORK_DIR / safe_order_id / safe_package_name).resolve()
    work_root = ORDER_WORK_DIR.resolve()
    if work_root not in package_root.parents or not package_root.exists():
        return None

    present_docs = [rel for rel in GENERATED_RELATIVE_FILES if (package_root / rel).exists()]
    missing_docs = [rel for rel in GENERATED_RELATIVE_FILES if rel not in present_docs]
    missing_runtime = [rel for rel in REQUIRED_RUNTIME_FILES if not (package_root / rel).exists()]
    seed_files = [rel for rel in OPTIONAL_SEED_FILES if (package_root / rel).exists()]
    build_log = _read_json(package_root / "build_log.json")
    delivery_docs = order.get("delivery_docs") if isinstance(order.get("delivery_docs"), dict) else {}

    docs_complete = not missing_docs
    source_complete = not missing_runtime and bool(seed_files)
    order_failed = str(order.get("status") or "").lower() == "failed"
    runnable = bool(delivery_docs.get("runnable", source_complete)) and source_complete and not order_failed
    failure_reason = _failure_reason(order, missing_runtime, missing_docs) if not runnable or not docs_complete else ""

    return {
        "order_id": order_id,
        "package_name": package_name,
        "checked_from": "workspace",
        "runnable": runnable,
        "docs_complete": docs_complete,
        "source_complete": source_complete,
        "status": "passed" if runnable and docs_complete else "blocked",
        "status_label": "可交付" if runnable and docs_complete else "需处理",
        "failure_reason": failure_reason,
        "missing_docs": missing_docs,
        "present_docs_count": len(present_docs),
        "expected_docs_count": len(GENERATED_RELATIVE_FILES),
        "missing_runtime": missing_runtime,
        "seed_files": seed_files,
        "build_status": {
            "backend": _module_status(build_log, "backend"),
            "frontend": _module_status(build_log, "frontend"),
        },
        "key_files": {
            "manifest": (package_root / "manifest.json").exists(),
            "build_log": (package_root / "build_log.json").exists(),
            "application_yml": (package_root / "backend/src/main/resources/application.yml").exists(),
            "init_sql": (package_root / "backend/src/main/resources/db/init-db.sql").exists(),
            "frontend_package": (package_root / "frontend/package.json").exists(),
        },
        "download_url": order.get("download_url") or "",
        "zip_size": order.get("zip_size") or 0,
        "updated_at": order.get("updated_at") or order.get("created_at") or "",
    }


def _zip_check(order: dict[str, Any]) -> dict[str, Any]:
    order_id = str(order.get("order_id") or "")
    zip_name = str(order.get("zip_name") or "")
    safe_zip_name = _safe_slug(zip_name)
    if safe_zip_name != zip_name:
        raise ValueError("invalid package name")
    zip_path = (ORDER_PACKAGE_DIR / safe_zip_name).resolve()
    package_root = ORDER_PACKAGE_DIR.resolve()
    if package_root not in zip_path.parents or not zip_path.exists():
        raise FileNotFoundError(f"order package not found: {order_id}")

    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()

    def has_rel(rel: str) -> bool:
        return any(name.endswith("/" + rel) or name == rel for name in names)

    present_docs = [rel for rel in GENERATED_RELATIVE_FILES if has_rel(rel)]
    missing_docs = [rel for rel in GENERATED_RELATIVE_FILES if rel not in present_docs]
    missing_runtime = [rel for rel in REQUIRED_RUNTIME_FILES if not has_rel(rel)]
    seed_files = [rel for rel in OPTIONAL_SEED_FILES if has_rel(rel)]
    docs_complete = not missing_docs
    source_complete = not missing_runtime and bool(seed_files)
    order_failed = str(order.get("status") or "").lower() == "failed"
    delivery_docs = order.get("delivery_docs") if isinstance(order.get("delivery_docs"), dict) else {}
    runnable = bool(delivery_docs.get("runnable", source_complete)) and source_complete and not order_failed

    return {
        "order_id": order_id,
        "package_name": order.get("package_name") or "",
        "checked_from": "zip",
        "runnable": runnable,
        "docs_complete": docs_complete,
        "source_complete": source_complete,
        "status": "passed" if runnable and docs_complete else "blocked",
        "status_label": "可交付" if runnable and docs_complete else "需处理",
        "failure_reason": _failure_reason(order, missing_runtime, missing_docs) if not runnable or not docs_complete else "",
        "missing_docs": missing_docs,
        "present_docs_count": len(present_docs),
        "expected_docs_count": len(GENERATED_RELATIVE_FILES),
        "missing_runtime": missing_runtime,
        "seed_files": seed_files,
        "build_status": {"backend": "unknown", "frontend": "unknown"},
        "key_files": {
            "manifest": has_rel("manifest.json"),
            "build_log": has_rel("build_log.json"),
            "application_yml": has_rel("backend/src/main/resources/application.yml"),
            "init_sql": has_rel("backend/src/main/resources/db/init-db.sql"),
            "frontend_package": has_rel("frontend/package.json"),
        },
        "download_url": order.get("download_url") or "",
        "zip_size": order.get("zip_size") or 0,
        "updated_at": order.get("updated_at") or order.get("created_at") or "",
    }


def get_order_delivery_check(order_id: str) -> dict[str, Any]:
    order = get_order(order_id)
    check = _workspace_check(order)
    if check is None:
        check = _zip_check(order)
    check["order_status"] = order.get("status") or ""
    check["kind"] = order.get("kind") or ""
    check["title"] = order.get("title") or ""
    check["project_name"] = order.get("project_name") or ""
    check["customer_name"] = order.get("customer_name") or ""
    return check
