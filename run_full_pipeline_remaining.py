from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from bishe_factory.backend_scaffold import GENERATED_DIR
from bishe_factory.config import ROOT_DIR


REMAINING_PROJECTS = [
    "takeout_order_system",
    "lost_found_platform",
    "dormitory_management_system",
    "used_book_trade_system",
    "campus_forum_system",
    "library_borrow_system",
    "student_score_system",
    "campus_recruitment_system",
    "hospital_appointment_system",
]


def now_ms() -> int:
    return int(time.time() * 1000)


def tail(value: str, limit: int = 12000) -> str:
    if len(value) <= limit:
        return value
    return value[-limit:]


def command_text(command: list[str]) -> str:
    return " ".join(command)


def run_command(
    command: list[str],
    cwd: Path,
    timeout: int,
    env: dict[str, str] | None = None,
) -> dict[str, Any]:
    started = now_ms()
    result: dict[str, Any] = {
        "command": command_text(command),
        "cwd": str(cwd.relative_to(ROOT_DIR)) if cwd.is_relative_to(ROOT_DIR) else str(cwd),
        "started_at": started,
        "status": "running",
    }
    try:
        completed = subprocess.run(
            command,
            cwd=str(cwd),
            env=env,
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
    except subprocess.TimeoutExpired as exc:
        result.update(
            {
                "finished_at": now_ms(),
                "returncode": None,
                "stdout": tail(exc.stdout or "" if isinstance(exc.stdout, str) else ""),
                "stderr": tail(exc.stderr or "" if isinstance(exc.stderr, str) else ""),
                "status": "timeout",
                "error": f"timeout after {timeout}s",
            }
        )
    except Exception as exc:  # noqa: BLE001 - batch runner must not stop on one project.
        result.update(
            {
                "finished_at": now_ms(),
                "returncode": None,
                "stdout": "",
                "stderr": "",
                "status": "exception",
                "error": repr(exc),
            }
        )
    return result


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def project_log(project_dir: Path, state: dict[str, Any]) -> None:
    build_log_path = project_dir / "build_log.json"
    build_log = load_json(build_log_path)
    build_log["full_pipeline_remaining_v0"] = state
    write_json(build_log_path, build_log)


def java_env(java_home: str) -> dict[str, str]:
    env = os.environ.copy()
    env["JAVA_HOME"] = java_home
    env["Path"] = f"{java_home}\\bin;{env.get('Path', '')}"
    return env


def run_project(slug: str, java_home: str, maven_cmd: str) -> dict[str, Any]:
    project_dir = GENERATED_DIR / slug
    frontend_dir = project_dir / "frontend"
    backend_dir = project_dir / "backend"
    state: dict[str, Any] = {
        "project_slug": slug,
        "status": "running",
        "started_at": now_ms(),
        "steps": {},
    }

    def flush() -> None:
        state["updated_at"] = now_ms()
        project_log(project_dir, state)

    try:
        if not frontend_dir.exists() or not backend_dir.exists():
            state["status"] = "failed"
            state["error"] = "missing frontend or backend directory"
            return state

        install = run_command(
            ["npm.cmd", "install", "--registry=https://registry.npmmirror.com"],
            frontend_dir,
            timeout=300,
        )
        state["steps"]["npm_install"] = install
        flush()
        if install["status"] != "success":
            state["status"] = "skipped_after_frontend_install"
            state["finished_at"] = now_ms()
            return state

        first_build = run_command(["npm.cmd", "run", "build"], frontend_dir, timeout=180)
        state["steps"]["frontend_build_before_codegen"] = first_build
        flush()
        if first_build["status"] != "success":
            state["status"] = "skipped_after_frontend_build"
            state["finished_at"] = now_ms()
            return state

        plan = run_command(
            [sys.executable, "run_business_feature_scaffold.py", slug, "--all"],
            ROOT_DIR,
            timeout=120,
        )
        state["steps"]["business_feature_plan"] = plan
        flush()
        if plan["status"] != "success":
            state["status"] = "failed_in_plan"
            state["finished_at"] = now_ms()
            return state

        codegen = run_command(
            [sys.executable, "-m", "bishe_factory.business_feature_codegen", slug],
            ROOT_DIR,
            timeout=120,
        )
        state["steps"]["business_feature_codegen"] = codegen
        flush()
        if codegen["status"] != "success":
            state["status"] = "failed_in_codegen"
            state["finished_at"] = now_ms()
            return state

        backend_compile = run_command(
            [maven_cmd, "clean", "compile", "-q"],
            backend_dir,
            timeout=240,
            env=java_env(java_home),
        )
        state["steps"]["backend_compile_after_codegen"] = backend_compile
        flush()
        if backend_compile["status"] != "success":
            state["status"] = "failed_in_backend_verify"
            state["finished_at"] = now_ms()
            return state

        final_build = run_command(["npm.cmd", "run", "build"], frontend_dir, timeout=180)
        state["steps"]["frontend_build_after_codegen"] = final_build
        flush()
        if final_build["status"] != "success":
            state["status"] = "failed_in_frontend_verify"
            state["finished_at"] = now_ms()
            return state

        state["status"] = "success"
        state["finished_at"] = now_ms()
        return state
    except Exception as exc:  # noqa: BLE001 - keep the batch moving.
        state["status"] = "exception"
        state["error"] = repr(exc)
        state["finished_at"] = now_ms()
        return state
    finally:
        project_log(project_dir, state)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--java-home", default=r"C:\Users\kxm\.jdks\graalvm-jdk-17.0.12")
    parser.add_argument("--maven-cmd", default=r"F:\apache-maven-3.9.16-bin\bin\mvn.cmd")
    parser.add_argument("--projects", nargs="*", default=REMAINING_PROJECTS)
    args = parser.parse_args()

    summary: dict[str, Any] = {
        "started_at": now_ms(),
        "projects": {},
    }
    for slug in args.projects:
        print(f"[pipeline] start {slug}", flush=True)
        result = run_project(slug, args.java_home, args.maven_cmd)
        summary["projects"][slug] = {
            "status": result.get("status"),
            "started_at": result.get("started_at"),
            "finished_at": result.get("finished_at"),
        }
        print(f"[pipeline] done {slug}: {result.get('status')}", flush=True)

    summary["finished_at"] = now_ms()
    statuses = [item["status"] for item in summary["projects"].values()]
    summary["success"] = sum(1 for status in statuses if status == "success")
    summary["failed_or_skipped"] = len(statuses) - summary["success"]
    write_json(GENERATED_DIR / "full_pipeline_remaining_summary.json", summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
