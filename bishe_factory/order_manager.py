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


ORDER_ROOT = ROOT_DIR / "order_center"
ORDER_RECORD_DIR = ORDER_ROOT / "records"
ORDER_PACKAGE_DIR = ORDER_ROOT / "packages"
ORDER_WORK_DIR = ORDER_ROOT / "workspaces"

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


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _safe_slug(value: str, fallback: str = "order") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "-", value.strip())
    cleaned = cleaned.strip(".-")[:90]
    return cleaned or fallback


def _make_order_id(kind: str, title: str) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    digest = hashlib.sha1(f"{kind}|{title}|{_now()}".encode("utf-8")).hexdigest()[:8]
    return _safe_slug(f"{timestamp}_{kind}_{digest}", "order")


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _ignore_copy_entries(_: str, names: list[str]) -> set[str]:
    ignored: set[str] = set()
    for name in names:
        if name in IGNORED_DIRS or Path(name).suffix.lower() in IGNORED_SUFFIXES:
            ignored.add(name)
    return ignored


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


def _write_order_files(package_root: Path, order: dict[str, Any]) -> None:
    order_info = {
        key: value
        for key, value in order.items()
        if key not in {"metadata"}
    }
    order_info["metadata"] = order.get("metadata", {})
    (package_root / "order-info.json").write_text(
        json.dumps(order_info, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    lines = [
        "# Order Delivery",
        "",
        f"- Order ID: {order['order_id']}",
        f"- Kind: {order['kind']}",
        f"- Status: {order['status']}",
        f"- Title: {order['title']}",
        f"- Customer: {order.get('customer_name') or 'not provided'}",
        f"- Project Name: {order.get('project_name') or 'not provided'}",
        f"- Source Project: {order.get('source_project_slug') or 'not provided'}",
        f"- Created At: {order['created_at']}",
        "",
        "## Notes",
        "",
        order.get("notes") or "No extra notes.",
    ]
    (package_root / "ORDER_DELIVERY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def create_delivery_order(
    *,
    kind: str,
    title: str,
    source_dir: Path,
    package_name: str,
    status: str = "completed",
    customer_name: str = "",
    project_name: str = "",
    source_project_slug: str = "",
    notes: str = "",
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    source_path = source_dir.resolve()
    root = ROOT_DIR.resolve()
    if root not in source_path.parents and source_path != root:
        raise ValueError("source_dir must be inside workspace")
    if not source_path.exists() or not source_path.is_dir():
        raise FileNotFoundError(f"source_dir not found: {source_dir}")

    order_id = _make_order_id(kind, title)
    safe_package_name = _safe_slug(package_name, "delivery")
    work_root = ORDER_WORK_DIR / order_id
    package_root = work_root / safe_package_name
    zip_path = ORDER_PACKAGE_DIR / f"{order_id}.zip"

    ORDER_RECORD_DIR.mkdir(parents=True, exist_ok=True)
    ORDER_PACKAGE_DIR.mkdir(parents=True, exist_ok=True)
    ORDER_WORK_DIR.mkdir(parents=True, exist_ok=True)
    if work_root.exists():
        shutil.rmtree(work_root)
    shutil.copytree(source_path, package_root, ignore=_ignore_copy_entries)

    now = _now()
    order: dict[str, Any] = {
        "order_id": order_id,
        "kind": kind,
        "title": title,
        "status": status,
        "customer_name": customer_name,
        "project_name": project_name,
        "source_project_slug": source_project_slug,
        "notes": notes,
        "source_dir": str(source_path.relative_to(ROOT_DIR)),
        "package_name": safe_package_name,
        "zip_name": zip_path.name,
        "download_url": f"/api/orders/{order_id}/download",
        "created_at": now,
        "updated_at": now,
        "metadata": metadata or {},
    }
    order["delivery_docs"] = write_delivery_docs(package_root, order=order)
    _write_order_files(package_root, order)
    if zip_path.exists():
        zip_path.unlink()
    order["packaged_file_count"] = _zip_dir(package_root, zip_path)
    order["zip_size"] = zip_path.stat().st_size
    _write_json(ORDER_RECORD_DIR / f"{order_id}.json", order)
    return order


def list_orders(limit: int = 50) -> list[dict[str, Any]]:
    if not ORDER_RECORD_DIR.exists():
        return []
    orders: list[dict[str, Any]] = []
    for path in sorted(ORDER_RECORD_DIR.glob("*.json"), reverse=True):
        order = _read_json(path)
        orders.append(order)
        if len(orders) >= limit:
            break
    return orders


def get_order(order_id: str) -> dict[str, Any]:
    safe_id = _safe_slug(order_id)
    if safe_id != order_id:
        raise ValueError("invalid order id")
    path = ORDER_RECORD_DIR / f"{safe_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"order not found: {order_id}")
    return _read_json(path)


def get_order_zip(order_id: str) -> Path:
    order = get_order(order_id)
    zip_name = str(order.get("zip_name") or "")
    safe_zip_name = _safe_slug(zip_name)
    if safe_zip_name != zip_name:
        raise ValueError("invalid package name")
    zip_path = (ORDER_PACKAGE_DIR / safe_zip_name).resolve()
    package_root = ORDER_PACKAGE_DIR.resolve()
    if package_root not in zip_path.parents:
        raise ValueError("invalid package path")
    if not zip_path.exists():
        raise FileNotFoundError(f"order package not found: {order_id}")
    return zip_path
