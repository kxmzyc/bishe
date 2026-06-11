from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from bishe_factory.backend_scaffold import GENERATED_DIR
from bishe_factory.config import ROOT_DIR


REQUEST_TS = """import axios from 'axios'
import { ElMessage } from 'element-plus'

export const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

request.interceptors.response.use(
  response => response.data,
  error => {
    const message =
      error?.response?.data?.message ||
      error?.response?.data?.error ||
      error?.message ||
      'Request failed; check required fields or backend service.'
    ElMessage.error(message)
    return Promise.reject(error)
  },
)
"""


TARGET_EXPR = "process.env.VITE_API_TARGET || 'http://127.0.0.1:8080'"


def now_ms() -> int:
    return int(time.time() * 1000)


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT_DIR)) if path.is_relative_to(ROOT_DIR) else str(path)


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def patch_request(path: Path) -> dict[str, Any]:
    before = path.read_text(encoding="utf-8-sig") if path.exists() else ""
    changed = before != REQUEST_TS
    if changed:
        path.write_text(REQUEST_TS, encoding="utf-8")
    return {"path": rel(path), "changed": changed, "status": "success"}


def patch_vite(path: Path) -> dict[str, Any]:
    before = path.read_text(encoding="utf-8-sig")
    after = re.sub(
        r"target:\s*(?:process\.env\.VITE_API_TARGET\s*\|\|\s*)?['\"]http://127\.0\.0\.1:8080['\"]",
        f"target: {TARGET_EXPR}",
        before,
        count=1,
    )
    changed = before != after
    if changed:
        path.write_text(after, encoding="utf-8")
    return {"path": rel(path), "changed": changed, "status": "success"}


def patch_project(project_dir: Path) -> dict[str, Any]:
    result: dict[str, Any] = {
        "project_slug": project_dir.name,
        "started_at": now_ms(),
        "status": "running",
        "checks": {},
    }
    frontend_dir = project_dir / "frontend"
    try:
        request_path = frontend_dir / "src/api/request.ts"
        vite_path = frontend_dir / "vite.config.ts"
        if not request_path.exists() or not vite_path.exists():
            result["status"] = "skipped_missing_frontend_files"
            return result
        result["checks"]["request_ts"] = patch_request(request_path)
        result["checks"]["vite_config"] = patch_vite(vite_path)
        result["status"] = "success"
        return result
    except Exception as exc:  # noqa: BLE001 - batch hardening must continue.
        result["status"] = "exception"
        result["error"] = repr(exc)
        return result
    finally:
        result["finished_at"] = now_ms()
        build_log_path = project_dir / "build_log.json"
        build_log = read_json(build_log_path)
        build_log["delivery_hardening"] = result
        write_json(build_log_path, build_log)


def main() -> int:
    report: dict[str, Any] = {
        "started_at": now_ms(),
        "projects": {},
    }
    for project_dir in sorted(path for path in GENERATED_DIR.iterdir() if path.is_dir()):
        result = patch_project(project_dir)
        report["projects"][project_dir.name] = result
        print(f"[hardening] {project_dir.name}: {result['status']}", flush=True)
    statuses = [item["status"] for item in report["projects"].values()]
    report["finished_at"] = now_ms()
    report["success"] = sum(1 for status in statuses if status == "success")
    report["failed"] = len(statuses) - report["success"]
    write_json(GENERATED_DIR / "delivery_hardening_summary.json", report)
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
