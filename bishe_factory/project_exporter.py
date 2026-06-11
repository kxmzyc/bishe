from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any

from bishe_factory.config import ROOT_DIR
from bishe_factory.delivery_docs import write_delivery_docs
from bishe_factory.order_manager import create_delivery_order


GENERATED_DIR = ROOT_DIR / "generated_projects"
EXPORT_DIR = ROOT_DIR / "delivery_exports"
EXPORT_WORK_DIR = EXPORT_DIR / "workspaces"
EXPORT_PACKAGE_DIR = EXPORT_DIR / "packages"

IGNORED_DIRS = {
    ".git",
    ".idea",
    ".vscode",
    "__pycache__",
    "dist",
    "node_modules",
    "target",
}
IGNORED_SUFFIXES = {".log", ".tmp"}
TEXT_EXTENSIONS = {".md", ".json", ".txt", ".yml", ".yaml", ".sql"}


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _safe_slug(value: str, fallback: str = "untitled") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "-", value.strip())
    cleaned = cleaned.strip(".-")[:80]
    return cleaned or fallback


def _project_dir(slug: str) -> Path:
    safe_slug = _safe_slug(slug)
    if safe_slug != slug:
        raise ValueError("invalid project slug")
    project_dir = (GENERATED_DIR / safe_slug).resolve()
    generated_root = GENERATED_DIR.resolve()
    if generated_root not in project_dir.parents:
        raise ValueError("invalid project path")
    if not (project_dir / "manifest.json").exists():
        raise FileNotFoundError(f"project not found: {slug}")
    return project_dir


def _build_status(project_dir: Path) -> dict[str, str]:
    log_path = project_dir / "build_log.json"
    if not log_path.exists():
        return {"backend": "missing", "frontend": "missing"}
    build_log = _read_json(log_path)
    return {
        "backend": str(build_log.get("backend", {}).get("status", "missing")),
        "frontend": str(build_log.get("frontend", {}).get("status", "missing")),
    }


def _manifest_summary(project_dir: Path) -> dict[str, Any]:
    manifest = _read_json(project_dir / "manifest.json")
    slug = str(manifest.get("slug") or project_dir.name)
    build = _build_status(project_dir)
    frontend_dir = project_dir / "frontend"
    backend_dir = project_dir / "backend"
    return {
        "slug": slug,
        "system_name": manifest.get("system_name") or slug,
        "topic": manifest.get("topic") or "",
        "tables": manifest.get("tables", 0),
        "frontend_stage": manifest.get("frontend_stage") or "unknown",
        "has_backend": backend_dir.exists(),
        "has_frontend": frontend_dir.exists(),
        "backend_build": build["backend"],
        "frontend_build": build["frontend"],
        "updated_at": int(project_dir.stat().st_mtime),
    }


def list_projects() -> list[dict[str, Any]]:
    if not GENERATED_DIR.exists():
        return []
    projects: list[dict[str, Any]] = []
    for manifest_path in sorted(GENERATED_DIR.glob("*/manifest.json")):
        projects.append(_manifest_summary(manifest_path.parent))
    return projects


def _ignore_copy_entries(_: str, names: list[str]) -> set[str]:
    ignored: set[str] = set()
    for name in names:
        path_name = Path(name)
        if name in IGNORED_DIRS or path_name.suffix.lower() in IGNORED_SUFFIXES:
            ignored.add(name)
    return ignored


def _count_files(path: Path) -> int:
    total = 0
    for current, dirs, files in os.walk(path):
        dirs[:] = [name for name in dirs if name not in IGNORED_DIRS]
        total += len(files)
    return total


def _write_delivery_files(package_root: Path, delivery: dict[str, Any]) -> None:
    info_json = package_root / "delivery-info.json"
    info_json.write_text(
        json.dumps(delivery, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    lines = [
        "# Delivery Information",
        "",
        f"- Export ID: {delivery['export_id']}",
        f"- Source Project: {delivery['source_project_slug']}",
        f"- Source System: {delivery['source_system_name']}",
        f"- Customer: {delivery['customer_name']}",
        f"- Project Name: {delivery['project_name']}",
        f"- Contact: {delivery['contact'] or 'not provided'}",
        f"- Created At: {delivery['created_at']}",
        "",
        "## Delivery Notes",
        "",
        delivery["notes"] or "No extra notes.",
        "",
        "## Package Contents",
        "",
        "- backend/: Spring Boot backend source",
        "- frontend/: Vue 3 frontend source",
        "- docs/: smoke evidence and project documents when present",
        "- manifest.json and build_log.json: source project metadata",
    ]
    (package_root / "DELIVERY_INFO.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _patch_manifest(package_root: Path, delivery: dict[str, Any]) -> None:
    manifest_path = package_root / "manifest.json"
    if not manifest_path.exists():
        return
    manifest = _read_json(manifest_path)
    manifest["delivery"] = {
        "export_id": delivery["export_id"],
        "customer_name": delivery["customer_name"],
        "project_name": delivery["project_name"],
        "contact": delivery["contact"],
        "created_at": delivery["created_at"],
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _zip_dir(source_dir: Path, zip_path: Path) -> int:
    file_count = 0
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in sorted(source_dir.rglob("*")):
            if file_path.is_dir():
                continue
            if any(part in IGNORED_DIRS for part in file_path.parts):
                continue
            archive.write(file_path, file_path.relative_to(source_dir.parent))
            file_count += 1
    return file_count


def create_quick_export(payload: dict[str, Any]) -> dict[str, Any]:
    project_slug = str(payload.get("project_slug") or "").strip()
    customer_name = str(payload.get("customer_name") or "").strip()
    project_name = str(payload.get("project_name") or "").strip()
    contact = str(payload.get("contact") or "").strip()
    notes = str(payload.get("notes") or "").strip()

    if not project_slug:
        raise ValueError("project_slug is required")
    if not customer_name:
        raise ValueError("customer_name is required")
    if not project_name:
        raise ValueError("project_name is required")

    source_dir = _project_dir(project_slug)
    manifest = _read_json(source_dir / "manifest.json")
    source_system_name = str(manifest.get("system_name") or project_slug)
    created_at = datetime.now().astimezone().isoformat(timespec="seconds")
    export_hash = hashlib.sha1(
        f"{project_slug}|{customer_name}|{project_name}|{created_at}".encode("utf-8")
    ).hexdigest()[:8]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_id = _safe_slug(f"{timestamp}_{project_slug}_{export_hash}", "quick_export")

    package_name = f"{project_slug}_delivery"
    work_root = EXPORT_WORK_DIR / export_id
    package_root = work_root / package_name
    EXPORT_WORK_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_PACKAGE_DIR.mkdir(parents=True, exist_ok=True)
    if work_root.exists():
        shutil.rmtree(work_root)
    shutil.copytree(source_dir, package_root, ignore=_ignore_copy_entries)

    delivery = {
        "export_id": export_id,
        "source_project_slug": project_slug,
        "source_system_name": source_system_name,
        "customer_name": customer_name,
        "project_name": project_name,
        "contact": contact,
        "notes": notes,
        "created_at": created_at,
        "copy_policy": "Excluded node_modules, target, dist, caches, and local IDE files.",
    }
    _patch_manifest(package_root, delivery)
    delivery["delivery_docs"] = write_delivery_docs(package_root, delivery=delivery)
    _write_delivery_files(package_root, delivery)

    zip_path = EXPORT_PACKAGE_DIR / f"{export_id}.zip"
    if zip_path.exists():
        zip_path.unlink()
    file_count = _zip_dir(package_root, zip_path)
    size = zip_path.stat().st_size
    order = create_delivery_order(
        kind="quick_export",
        title=f"Quick Export {project_slug}",
        source_dir=package_root,
        package_name=package_name,
        status="completed",
        customer_name=customer_name,
        project_name=project_name,
        source_project_slug=project_slug,
        notes=notes,
        metadata={
            "export_id": export_id,
            "legacy_zip_name": zip_path.name,
            "legacy_download_url": f"/api/quick-export/{export_id}/download",
        },
    )

    return {
        "status": "completed",
        "export_id": export_id,
        "order_id": order["order_id"],
        "project_slug": project_slug,
        "package_name": package_name,
        "zip_name": zip_path.name,
        "zip_size": size,
        "source_file_count": _count_files(source_dir),
        "packaged_file_count": file_count,
        "download_url": f"/api/quick-export/{export_id}/download",
        "order_download_url": order["download_url"],
        "order": order,
        "delivery": delivery,
    }


def get_export_zip(export_id: str) -> Path:
    safe_export_id = _safe_slug(export_id)
    if safe_export_id != export_id:
        raise ValueError("invalid export id")
    zip_path = (EXPORT_PACKAGE_DIR / f"{safe_export_id}.zip").resolve()
    package_root = EXPORT_PACKAGE_DIR.resolve()
    if package_root not in zip_path.parents:
        raise ValueError("invalid export path")
    if not zip_path.exists():
        raise FileNotFoundError(f"export not found: {export_id}")
    return zip_path
