from __future__ import annotations

import argparse
import json
import os
import re
import socket
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from bishe_factory.backend_scaffold import GENERATED_DIR
from bishe_factory.config import ROOT_DIR


ONLINE_EXAM_VIEW_OVERRIDES = {
    "exam-lifecycle-states": "frontend/src/views/ExamPublishView.vue",
    "paper-composition-validation": "frontend/src/views/PaperComposeView.vue",
    "score-dashboard": "frontend/src/views/ScoreStatView.vue",
}


SAMPLES = [
    {
        "slug": "online_exam_system",
        "port": 18080,
        "db_name": "online_exam_system",
        "crud": {"method": "GET", "path": "/api/subject?current=1&size=1"},
        "business": {"method": "GET", "path": "/api/stat/exam-score"},
        "frontend_view": "frontend/src/views/ScoreStatView.vue",
    },
    {
        "slug": "takeout_order_system",
        "port": 18081,
        "db_name": "takeout_order_system",
        "crud": {"method": "GET", "path": "/api/sys-user?current=1&size=1"},
        "business": {"method": "POST", "path": "/api/cart/items", "body": {"action": "acceptance-smoke"}},
        "frontend_view": "frontend/src/views/CartMergeRuleView.vue",
    },
    {
        "slug": "hospital_appointment_system",
        "port": 18082,
        "db_name": "hospital_appointment_system",
        "crud": {"method": "GET", "path": "/api/sys-user?current=1&size=1"},
        "business": {"method": "POST", "path": "/api/schedules", "body": {"action": "acceptance-smoke"}},
        "frontend_view": "frontend/src/views/AppointmentInventoryControlView.vue",
    },
]


def now_ms() -> int:
    return int(time.time() * 1000)


def tail(value: str, limit: int = 10000) -> str:
    return value if len(value) <= limit else value[-limit:]


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT_DIR)) if path.is_relative_to(ROOT_DIR) else str(path)


def run_command(
    command: list[str],
    cwd: Path,
    timeout: int,
    env: dict[str, str] | None = None,
    input_text: str | None = None,
) -> dict[str, Any]:
    started = now_ms()
    try:
        completed = subprocess.run(
            command,
            cwd=str(cwd),
            env=env,
            input=input_text,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=timeout,
            check=False,
        )
        return {
            "command": " ".join(command),
            "cwd": rel(cwd),
            "started_at": started,
            "finished_at": now_ms(),
            "status": "success" if completed.returncode == 0 else "failed",
            "returncode": completed.returncode,
            "stdout": tail(completed.stdout or ""),
            "stderr": tail(completed.stderr or ""),
        }
    except Exception as exc:  # noqa: BLE001 - smoke must report, not crash.
        return {
            "command": " ".join(command),
            "cwd": rel(cwd),
            "started_at": started,
            "finished_at": now_ms(),
            "status": "exception",
            "error": repr(exc),
            "stdout": "",
            "stderr": "",
        }


def java_env(java_home: str, port: int, db_name: str, db_user: str, db_password: str) -> dict[str, str]:
    env = os.environ.copy()
    env["JAVA_HOME"] = java_home
    env["Path"] = f"{java_home}\\bin;{env.get('Path', '')}"
    env["SERVER_PORT"] = str(port)
    env["DB_NAME"] = db_name
    env["DB_USERNAME"] = db_user
    env["DB_PASSWORD"] = db_password
    return env


def strip_database_switches(sql: str) -> str:
    lines = []
    skipping_create_database = False
    for line in sql.splitlines():
        if skipping_create_database:
            if ";" in line:
                skipping_create_database = False
            continue
        if re.match(r"\s*CREATE\s+DATABASE\b", line, re.IGNORECASE):
            if ";" not in line:
                skipping_create_database = True
            continue
        if re.match(r"\s*DROP\s+DATABASE\b", line, re.IGNORECASE):
            continue
        if re.match(r"\s*DEFAULT\s+CHARACTER\s+SET\b", line, re.IGNORECASE):
            continue
        if re.match(r"\s*DEFAULT\s+COLLATE\b", line, re.IGNORECASE):
            continue
        if re.match(r"\s*COLLATE\s+\S+\s*;?\s*$", line, re.IGNORECASE):
            continue
        if re.match(r"\s*USE\s+", line, re.IGNORECASE):
            continue
        lines.append(line)
    return "\n".join(lines)


def mysql_legacy_charset_sql(sql: str) -> str:
    normalized = (
        sql.replace("utf8mb4_general_ci", "utf8_general_ci")
        .replace("utf8mb4_unicode_ci", "utf8_general_ci")
        .replace("utf8mb4", "utf8")
    )
    normalized = re.sub(
        r"(?im)^\s*CONSTRAINT\s+chk_[a-zA-Z0-9_]+\s+CHECK\s*\([^;\n]+\),?\s*$\n?",
        "",
        normalized,
    )
    normalized = re.sub(r",\s*\n(\s*\)\s*ENGINE=)", r"\n\1", normalized)
    return normalized


def import_database(project_dir: Path, db_name: str, mysql_cmd: str, db_user: str, db_password: str) -> dict[str, Any]:
    db_dir = project_dir / "backend/src/main/resources/db"
    files = [db_dir / "init-db.sql", db_dir / "seed-data.sql", db_dir / "demo-seed.sql"]
    sql_parts = [
        f"CREATE DATABASE IF NOT EXISTS `{db_name}` DEFAULT CHARACTER SET utf8 DEFAULT COLLATE utf8_general_ci;",
        f"USE `{db_name}`;",
    ]
    existing = []
    for path in files:
        if path.exists():
            existing.append(rel(path))
            sql_parts.append(strip_database_switches(path.read_text(encoding="utf-8-sig")))
    sql_text = mysql_legacy_charset_sql("\n".join(sql_parts))
    command = [mysql_cmd, f"-u{db_user}", f"-p{db_password}", "--default-character-set=utf8"]
    result = run_command(command, ROOT_DIR, timeout=120, input_text=sql_text)
    if result["status"] != "success" and "Character set" in result.get("stderr", ""):
        fallback_command = [mysql_cmd, f"-u{db_user}", f"-p{db_password}"]
        fallback = run_command(fallback_command, ROOT_DIR, timeout=120, input_text=sql_text)
        fallback["fallback_from"] = result
        result = fallback
    result["sql_files"] = existing
    return result


def wait_for_port(port: int, timeout: int = 60) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                return True
        time.sleep(1)
    return False


def http_call(port: int, spec: dict[str, Any]) -> dict[str, Any]:
    url = f"http://127.0.0.1:{port}{spec['path']}"
    data = None
    headers = {}
    if spec.get("body") is not None:
        data = json.dumps(spec["body"]).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, method=spec["method"], headers=headers)
    started = now_ms()
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            body = response.read().decode("utf-8", errors="replace")
            return {
                "status": "success",
                "started_at": started,
                "finished_at": now_ms(),
                "method": spec["method"],
                "url": url,
                "http_status": response.status,
                "body": tail(body, 4000),
            }
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return {
            "status": "http_error",
            "started_at": started,
            "finished_at": now_ms(),
            "method": spec["method"],
            "url": url,
            "http_status": exc.code,
            "body": tail(body, 4000),
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "status": "exception",
            "started_at": started,
            "finished_at": now_ms(),
            "method": spec["method"],
            "url": url,
            "error": repr(exc),
        }


def slug_to_pascal(value: str) -> str:
    return "".join(part.capitalize() for part in re.split(r"[-_]+", value) if part)


def parse_api_focus(value: str, feature_slug: str) -> dict[str, Any]:
    parts = value.strip().split(maxsplit=1)
    if len(parts) != 2:
        return {"method": "POST", "path": f"/api/{feature_slug}", "body": {"action": "acceptance-smoke"}}
    method = parts[0].upper()
    path = re.sub(r"\{[^}]+\}", "1", parts[1])
    spec: dict[str, Any] = {"method": method, "path": path}
    if method in {"POST", "PUT", "PATCH"}:
        spec["body"] = {"action": feature_slug, "smoke": True}
    return spec


def parse_generated_controller_api(project_dir: Path, feature_slug: str) -> dict[str, Any] | None:
    controller_path = (
        project_dir
        / "backend/src/main/java/com/bishefactory/generated/backend/controller"
        / f"{slug_to_pascal(feature_slug)}Controller.java"
    )
    if not controller_path.exists():
        return None
    text = controller_path.read_text(encoding="utf-8-sig")
    base_match = re.search(r'@RequestMapping\("([^"]*)"\)', text)
    method_match = re.search(r"@(Get|Post|Put|Delete)Mapping\(\"([^\"]*)\"\)", text)
    if not method_match:
        return None
    base_path = base_match.group(1) if base_match else ""
    child_path = method_match.group(2)
    path = f"{base_path.rstrip('/')}/{child_path.lstrip('/')}"
    method = method_match.group(1).upper()
    return parse_api_focus(f"{method} {path}", feature_slug)


def load_feature_api_specs(project_dir: Path) -> list[dict[str, Any]]:
    features_dir = project_dir / "business_features"
    specs = []
    if not features_dir.exists():
        return specs
    for feature_dir in sorted(path for path in features_dir.iterdir() if path.is_dir()):
        plan_path = feature_dir / "feature-plan.json"
        if not plan_path.exists():
            continue
        plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))
        api_focus = str(plan.get("api_focus") or "")
        if not api_focus:
            continue
        feature_slug = feature_dir.name
        if project_dir.name == "online_exam_system" and feature_slug in ONLINE_EXAM_VIEW_OVERRIDES:
            view_path = ONLINE_EXAM_VIEW_OVERRIDES[feature_slug]
        else:
            view_path = f"frontend/src/views/{slug_to_pascal(feature_slug)}View.vue"
        specs.append(
            {
                "feature_slug": feature_slug,
                "api": parse_generated_controller_api(project_dir, feature_slug)
                or parse_api_focus(api_focus, feature_slug),
                "frontend_view": view_path,
            }
        )
    return specs


def infer_crud_spec(project_dir: Path) -> dict[str, Any]:
    controller_dir = project_dir / "backend/src/main/java/com/bishefactory/generated/backend/controller"
    preferred = controller_dir / "SysUserController.java"
    candidates = [preferred] if preferred.exists() else []
    candidates.extend(sorted(path for path in controller_dir.glob("*Controller.java") if path != preferred))
    for path in candidates:
        text = path.read_text(encoding="utf-8-sig")
        match = re.search(r'@RequestMapping\("([^"]+)"\)', text)
        if match and match.group(1) != "/api" and "@GetMapping" in text:
            return {"method": "GET", "path": f"{match.group(1)}?current=1&size=1"}
    return {"method": "GET", "path": "/api/sys-user?current=1&size=1"}


def build_all_samples() -> list[dict[str, Any]]:
    samples = []
    project_dirs = sorted(
        path
        for path in GENERATED_DIR.iterdir()
        if path.is_dir() and (path / "backend").exists() and (path / "frontend").exists()
    )
    for index, project_dir in enumerate(project_dirs):
        business_apis = load_feature_api_specs(project_dir)
        samples.append(
            {
                "slug": project_dir.name,
                "port": 18100 + index,
                "db_name": project_dir.name,
                "crud": infer_crud_spec(project_dir),
                "business_apis": business_apis,
            }
        )
    return samples


def start_backend(project_dir: Path, maven_cmd: str, env: dict[str, str]) -> tuple[subprocess.Popen[str], dict[str, Any]]:
    backend_dir = project_dir / "backend"
    started = now_ms()
    process = subprocess.Popen(
        [maven_cmd, "spring-boot:run", "-q"],
        cwd=str(backend_dir),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return process, {
        "command": f"{maven_cmd} spring-boot:run -q",
        "cwd": rel(backend_dir),
        "started_at": started,
        "pid": process.pid,
    }


def stop_backend(process: subprocess.Popen[str]) -> dict[str, Any]:
    stopped = {"stopped_at": now_ms()}
    if process.poll() is None:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                text=True,
                capture_output=True,
                check=False,
            )
        else:
            process.terminate()
        try:
            process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=10)
            stopped["killed"] = True
    try:
        stdout, stderr = process.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        stdout, stderr = process.communicate(timeout=10)
        stopped["killed_after_communicate_timeout"] = True
    stopped.update(
        {
            "returncode": process.returncode,
            "stdout_tail": tail(stdout or ""),
            "stderr_tail": tail(stderr or ""),
        }
    )
    return stopped


def load_build_log(project_dir: Path) -> dict[str, Any]:
    path = project_dir / "build_log.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def run_sample(sample: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    slug = sample["slug"]
    project_dir = GENERATED_DIR / slug
    result: dict[str, Any] = {
        "project_slug": slug,
        "started_at": now_ms(),
        "status": "running",
        "checks": {},
    }

    result["checks"]["database_import"] = import_database(
        project_dir,
        sample["db_name"],
        args.mysql_cmd,
        args.db_user,
        args.db_password,
    )
    build_log = load_build_log(project_dir)
    pipeline = build_log.get("full_pipeline_remaining_v0", {})
    result["checks"]["compiled_pipeline"] = {
        "backend": build_log.get("backend", {}).get("status"),
        "frontend_pipeline": pipeline.get("steps", {}).get("frontend_build_after_codegen", {}).get("status")
        or build_log.get("frontend", {}).get("status"),
    }
    business_specs = sample.get("business_apis") or [
        {
            "feature_slug": "sample",
            "api": sample["business"],
            "frontend_view": sample["frontend_view"],
        }
    ]
    result["checks"]["frontend_view_files"] = [
        {
            "feature_slug": item["feature_slug"],
            "path": rel(project_dir / item["frontend_view"]),
            "exists": (project_dir / item["frontend_view"]).exists(),
        }
        for item in business_specs
    ]
    result["checks"]["frontend_view_file"] = result["checks"]["frontend_view_files"][0] if business_specs else {}

    process: subprocess.Popen[str] | None = None
    try:
        process, startup = start_backend(
            project_dir,
            args.maven_cmd,
            java_env(args.java_home, sample["port"], sample["db_name"], args.db_user, args.db_password),
        )
        result["checks"]["backend_start"] = startup
        ready = wait_for_port(sample["port"], timeout=args.startup_timeout)
        startup["ready"] = ready
        startup["ready_at"] = now_ms() if ready else None
        if not ready:
            startup["status"] = "failed"
            result["status"] = "failed_backend_start"
            return result
        startup["status"] = "success"
        result["checks"]["crud_api"] = http_call(sample["port"], sample["crud"])
        business_results = []
        for item in business_specs:
            api_result = http_call(sample["port"], item["api"])
            api_result["feature_slug"] = item["feature_slug"]
            business_results.append(api_result)
        result["checks"]["business_apis"] = business_results
        result["checks"]["business_api"] = business_results[0] if business_results else {}
        business_success = bool(business_results) and all(item["status"] == "success" for item in business_results)
        frontend_success = all(item["exists"] for item in result["checks"]["frontend_view_files"])
        if (
            result["checks"]["database_import"]["status"] == "success"
            and result["checks"]["crud_api"]["status"] == "success"
            and business_success
            and frontend_success
        ):
            result["status"] = "success"
        else:
            result["status"] = "failed_api"
        return result
    finally:
        if process is not None:
            result["checks"]["backend_stop"] = stop_backend(process)
        result["finished_at"] = now_ms()


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def default_mysql_cmd() -> str:
    mysql8 = Path(r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe")
    return str(mysql8) if mysql8.exists() else r"C:\AppServ\MySQL\bin\mysql.exe"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--java-home", default=r"C:\Users\kxm\.jdks\graalvm-jdk-17.0.12")
    parser.add_argument("--maven-cmd", default=r"F:\apache-maven-3.9.16-bin\bin\mvn.cmd")
    parser.add_argument("--mysql-cmd", default=default_mysql_cmd())
    parser.add_argument("--db-user", default="root")
    parser.add_argument("--db-password", default="041029")
    parser.add_argument("--startup-timeout", type=int, default=90)
    parser.add_argument("--all", action="store_true", help="Run runtime smoke against all generated projects.")
    args = parser.parse_args()
    samples = build_all_samples() if args.all else SAMPLES

    report: dict[str, Any] = {
        "started_at": now_ms(),
        "mode": "all" if args.all else "samples",
        "samples": {},
    }
    for sample in samples:
        print(f"[acceptance] start {sample['slug']}", flush=True)
        try:
            result = run_sample(sample, args)
        except Exception as exc:  # noqa: BLE001 - keep the report complete.
            result = {
                "project_slug": sample["slug"],
                "status": "exception",
                "error": repr(exc),
                "finished_at": now_ms(),
            }
        report["samples"][sample["slug"]] = result
        print(f"[acceptance] done {sample['slug']}: {result['status']}", flush=True)

    statuses = [item["status"] for item in report["samples"].values()]
    report["finished_at"] = now_ms()
    report["success"] = sum(1 for status in statuses if status == "success")
    report["failed"] = len(statuses) - report["success"]
    write_json(GENERATED_DIR / "acceptance_smoke_report.json", report)
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
