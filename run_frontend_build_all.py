from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

from bishe_factory.backend_scaffold import GENERATED_DIR
from bishe_factory.config import ROOT_DIR


def now_ms() -> int:
    return int(time.time() * 1000)


def tail(value: str, limit: int = 12000) -> str:
    return value if len(value) <= limit else value[-limit:]


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT_DIR)) if path.is_relative_to(ROOT_DIR) else str(path)


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def npm_command() -> str:
    if os.name == "nt":
        return shutil.which("npm.cmd") or shutil.which("npm") or "npm.cmd"
    return shutil.which("npm") or "npm"


def run_build(project_dir: Path, timeout: int) -> dict[str, Any]:
    frontend_dir = project_dir / "frontend"
    npm = npm_command()
    started = now_ms()
    result: dict[str, Any] = {
        "project_slug": project_dir.name,
        "command": f"{npm} run build",
        "cwd": rel(frontend_dir),
        "started_at": started,
        "status": "running",
    }
    try:
        completed = subprocess.run(
            [npm, "run", "build"],
            cwd=str(frontend_dir),
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=timeout,
            check=False,
        )
        result.update(
            {
                "finished_at": now_ms(),
                "returncode": completed.returncode,
                "stdout": tail(completed.stdout or ""),
                "stderr": tail(completed.stderr or ""),
                "status": "success" if completed.returncode == 0 else "failed",
            }
        )
    except Exception as exc:  # noqa: BLE001 - all-project build must keep going.
        result.update({"finished_at": now_ms(), "status": "exception", "error": repr(exc)})
    build_log_path = project_dir / "build_log.json"
    build_log = read_json(build_log_path)
    build_log["delivery_frontend_build"] = result
    write_json(build_log_path, build_log)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()

    report: dict[str, Any] = {
        "started_at": now_ms(),
        "projects": {},
    }
    project_dirs = sorted(
        path
        for path in GENERATED_DIR.iterdir()
        if path.is_dir() and (path / "frontend/package.json").exists()
    )
    for project_dir in project_dirs:
        print(f"[frontend-build] start {project_dir.name}", flush=True)
        result = run_build(project_dir, args.timeout)
        report["projects"][project_dir.name] = result
        print(f"[frontend-build] done {project_dir.name}: {result['status']}", flush=True)
    statuses = [item["status"] for item in report["projects"].values()]
    report["finished_at"] = now_ms()
    report["success"] = sum(1 for status in statuses if status == "success")
    report["failed"] = len(statuses) - report["success"]
    write_json(GENERATED_DIR / "delivery_frontend_build_summary.json", report)
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
