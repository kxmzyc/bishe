from __future__ import annotations

import argparse
import concurrent.futures
import http.client
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any

from run_acceptance_smoke import (
    GENERATED_DIR,
    ROOT_DIR,
    default_mysql_cmd,
    import_database,
    java_env,
    now_ms,
    rel,
    run_command,
    wait_for_port,
    write_json,
)


PROJECT_SLUG = "hospital_appointment_system"
PROJECT_DIR = GENERATED_DIR / PROJECT_SLUG
DOCS_DIR = PROJECT_DIR / "docs"


def tail(value: str, limit: int = 20000) -> str:
    return value if len(value) <= limit else value[-limit:]


def run_command_large(command: list[str], cwd: Path, timeout: int, limit: int = 120000) -> dict[str, Any]:
    started = now_ms()
    try:
        completed = subprocess.run(
            command,
            cwd=str(cwd),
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
            "stdout": tail(completed.stdout or "", limit),
            "stderr": tail(completed.stderr or "", limit),
        }
    except Exception as exc:  # noqa: BLE001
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


def http_json(
    port: int,
    method: str,
    path: str,
    body: dict[str, Any] | None = None,
    timeout: int = 60,
) -> dict[str, Any]:
    url = f"http://127.0.0.1:{port}{path}"
    data = None
    headers = {}
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
        headers["Content-Length"] = str(len(data))
    started = now_ms()
    connection: http.client.HTTPConnection | None = None
    try:
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
        connection.request(method, path, body=data, headers=headers)
        response = connection.getresponse()
        raw_body = response.read().decode("utf-8", errors="replace")
        return {
            "status": "success" if 200 <= response.status < 400 else "http_error",
            "started_at": started,
            "finished_at": now_ms(),
            "method": method,
            "url": url,
            "http_status": response.status,
            "body": tail(raw_body),
            "json": json.loads(raw_body) if raw_body else None,
        }
    except Exception as exc:  # noqa: BLE001 - smoke evidence should capture the failure.
        return {
            "status": "exception",
            "started_at": started,
            "finished_at": now_ms(),
            "method": method,
            "url": url,
            "error": repr(exc),
        }
    finally:
        if connection is not None:
            connection.close()


def result_code(call: dict[str, Any]) -> int | None:
    payload = call.get("json")
    return payload.get("code") if isinstance(payload, dict) else None


def result_message(call: dict[str, Any]) -> str:
    payload = call.get("json")
    return str(payload.get("message") or "") if isinstance(payload, dict) else ""


def result_data(call: dict[str, Any]) -> dict[str, Any]:
    payload = call.get("json")
    data = payload.get("data") if isinstance(payload, dict) else None
    return data if isinstance(data, dict) else {}


def nested_data(call: dict[str, Any]) -> dict[str, Any]:
    data = result_data(call).get("data")
    return data if isinstance(data, dict) else {}


def slot_snapshot(call: dict[str, Any], key: str) -> dict[str, Any]:
    value = nested_data(call).get(key)
    return value if isinstance(value, dict) else {}


def assert_condition(acceptance: dict[str, bool], key: str, condition: bool) -> None:
    acceptance[key] = bool(condition)


def evidence_path(name: str) -> str:
    return rel(DOCS_DIR / name)


def mysql_diagnostics(args: argparse.Namespace) -> dict[str, Any]:
    sql = (
        f"USE `{PROJECT_SLUG}`; "
        "SHOW FULL PROCESSLIST; "
        "SELECT id, appointment_status, slot_id, queue_no, cancel_reason "
        "FROM appointment ORDER BY id; "
        "SELECT id, booked_count, slot_status FROM schedule_slot ORDER BY id; "
        "SHOW ENGINE INNODB STATUS;"
    )
    return run_command(
        [args.mysql_cmd, f"-u{args.db_user}", f"-p{args.db_password}", "--default-character-set=utf8", "-e", sql],
        ROOT_DIR,
        timeout=30,
    )


def read_tail(path: Path, limit: int = 20000) -> str:
    if not path.exists():
        return ""
    return tail(path.read_text(encoding="utf-8", errors="replace"), limit)


def start_backend_logged(
    args: argparse.Namespace,
) -> tuple[subprocess.Popen[str], dict[str, Any], Any, Any]:
    backend_dir = PROJECT_DIR / "backend"
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    stdout_path = DOCS_DIR / "hospital-deep-smoke-backend.out.log"
    stderr_path = DOCS_DIR / "hospital-deep-smoke-backend.err.log"
    stdout_handle = stdout_path.open("w", encoding="utf-8", errors="replace")
    stderr_handle = stderr_path.open("w", encoding="utf-8", errors="replace")
    started = now_ms()
    process = subprocess.Popen(
        [args.maven_cmd, "spring-boot:run", "-q"],
        cwd=str(backend_dir),
        env=java_env(args.java_home, args.port, PROJECT_SLUG, args.db_user, args.db_password),
        stdout=stdout_handle,
        stderr=stderr_handle,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return process, {
        "command": f"{args.maven_cmd} spring-boot:run -q",
        "cwd": rel(backend_dir),
        "started_at": started,
        "pid": process.pid,
        "stdout_log": rel(stdout_path),
        "stderr_log": rel(stderr_path),
    }, stdout_handle, stderr_handle


def stop_backend_logged(process: subprocess.Popen[str], stdout_handle: Any, stderr_handle: Any) -> dict[str, Any]:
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
    else:
        process.wait(timeout=5)
    stdout_handle.close()
    stderr_handle.close()
    stdout_path = DOCS_DIR / "hospital-deep-smoke-backend.out.log"
    stderr_path = DOCS_DIR / "hospital-deep-smoke-backend.err.log"
    stopped.update(
        {
            "returncode": process.returncode,
            "stdout_tail": read_tail(stdout_path),
            "stderr_tail": read_tail(stderr_path),
        }
    )
    return stopped


def jvm_diagnostics(args: argparse.Namespace) -> dict[str, Any]:
    jcmd = str(Path(args.java_home) / "bin" / "jcmd.exe")
    listing = run_command([jcmd], ROOT_DIR, timeout=15)
    candidates = []
    app_candidates = []
    for line in str(listing.get("stdout", "")).splitlines():
        if "GeneratedBackendApplication" in line or "spring-boot" in line:
            candidates.append(line)
        if "GeneratedBackendApplication" in line:
            app_candidates.append(line)
    selected = app_candidates[-1] if app_candidates else (candidates[-1] if candidates else None)
    pid = selected.split(maxsplit=1)[0] if selected else None
    diagnostics: dict[str, Any] = {
        "jcmd_list": listing,
        "candidates": candidates,
        "app_candidates": app_candidates,
        "selected_pid": pid,
    }
    if pid:
        diagnostics["thread_print"] = run_command_large([jcmd, pid, "Thread.print"], ROOT_DIR, timeout=30)
    return diagnostics


def http_json_with_probe(
    args: argparse.Namespace,
    port: int,
    method: str,
    path: str,
    body: dict[str, Any] | None = None,
    timeout: int = 60,
    probe_after: int = 2,
) -> dict[str, Any]:
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(http_json, port, method, path, body, timeout)
        try:
            return future.result(timeout=probe_after)
        except concurrent.futures.TimeoutError:
            probe = {
                "captured_at": now_ms(),
                "mysql": mysql_diagnostics(args),
                "jvm": jvm_diagnostics(args),
            }
            result = future.result(timeout=timeout + 5)
            result["probe_diagnostics"] = probe
            return result


def load_build_log() -> dict[str, Any]:
    path = PROJECT_DIR / "build_log.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def update_build_log(result: dict[str, Any]) -> None:
    build_log = load_build_log()
    build_log["hospital_deep_business_smoke"] = {
        "project_slug": PROJECT_SLUG,
        "status": result["status"],
        "started_at": result["started_at"],
        "finished_at": result["finished_at"],
        "command": "python run_hospital_deep_smoke.py",
        "evidence_files": result["evidence_files"],
        "acceptance": result["acceptance"],
        "checks": {
            "database_import": result["checks"].get("database_import", {}).get("status"),
            "backend_start": result["checks"].get("backend_start", {}).get("status"),
            "availability": result["acceptance"].get("available_slot_query_passed"),
            "full_slot_rejection": result["acceptance"].get("full_slot_rejected"),
            "booking_occupied_inventory": result["acceptance"].get("booking_occupied_inventory"),
            "cancel_released_inventory": result["acceptance"].get("cancel_released_inventory"),
            "rebook_after_release": result["acceptance"].get("rebook_after_release"),
            "checkin_entered_queue": result["acceptance"].get("checkin_entered_queue"),
        },
    }
    (PROJECT_DIR / "build_log.json").write_text(
        json.dumps(build_log, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def run_smoke(args: argparse.Namespace) -> dict[str, Any]:
    started = now_ms()
    result: dict[str, Any] = {
        "project_slug": PROJECT_SLUG,
        "started_at": started,
        "status": "running",
        "checks": {},
        "acceptance": {},
        "evidence_files": {
            "appointment_inventory": evidence_path("appointment-inventory-smoke.json"),
            "appointment_cancel_release": evidence_path("appointment-cancel-release-smoke.json"),
            "visit_queue": evidence_path("visit-queue-smoke.json"),
            "doctor_schedule_availability": evidence_path("doctor-schedule-availability-smoke.json"),
        },
    }
    process = None
    stdout_handle = None
    stderr_handle = None
    try:
        result["checks"]["database_import"] = import_database(
            PROJECT_DIR,
            PROJECT_SLUG,
            args.mysql_cmd,
            args.db_user,
            args.db_password,
        )
        if result["checks"]["database_import"]["status"] != "success":
            result["status"] = "failed_database_import"
            return result

        process, startup, stdout_handle, stderr_handle = start_backend_logged(args)
        result["checks"]["backend_start"] = startup
        ready = wait_for_port(args.port, timeout=args.startup_timeout)
        startup["ready"] = ready
        startup["ready_at"] = now_ms() if ready else None
        startup["status"] = "success" if ready else "failed"
        if not ready:
            result["status"] = "failed_backend_start"
            return result

        availability = http_json(
            args.port,
            "GET",
            "/api/appointments/available?doctorId=900001&date=2026-06-11",
        )
        full_slot_reject = http_json(
            args.port,
            "POST",
            "/api/schedules",
            {"smoke": True, "patientId": 900001, "slotId": 900001},
        )
        first_booking = http_json(
            args.port,
            "POST",
            "/api/schedules",
            {"smoke": True, "patientId": 900001, "slotId": 900002},
        )
        first_appointment_id = nested_data(first_booking).get("appointmentId")
        cancel = http_json_with_probe(
            args,
            args.port,
            "POST",
            f"/api/appointment/{first_appointment_id}/cancel",
            {"reason": "deep smoke release verification"},
        ) if first_appointment_id else {
            "status": "skipped",
            "reason": "first booking did not return appointmentId",
        }
        if cancel.get("status") in {"exception", "skipped"}:
            result["checks"]["cancel_timeout_diagnostics"] = mysql_diagnostics(args)
            result["checks"]["jvm_thread_diagnostics"] = jvm_diagnostics(args)
        second_booking = http_json(
            args.port,
            "POST",
            "/api/schedules",
            {"smoke": True, "patientId": 900001, "slotId": 900002},
        )
        check_in = http_json(
            args.port,
            "POST",
            "/api/appointments/900001/check-in",
            {"smoke": True},
        )

        calls = {
            "availability": availability,
            "full_slot_reject": full_slot_reject,
            "first_booking": first_booking,
            "cancel": cancel,
            "second_booking": second_booking,
            "check_in": check_in,
        }
        result["checks"]["http_calls"] = calls

        available_slots = nested_data(availability).get("availableSlots") or []
        available_slot_ids = {
            int(slot.get("slotId"))
            for slot in available_slots
            if isinstance(slot, dict) and slot.get("slotId") is not None
        }
        first_slot_before = slot_snapshot(first_booking, "slotBefore")
        first_slot_after = slot_snapshot(first_booking, "slotAfter")
        cancel_slot_after = slot_snapshot(cancel, "slotAfter")
        second_slot_before = slot_snapshot(second_booking, "slotBefore")
        second_slot_after = slot_snapshot(second_booking, "slotAfter")
        checkin_data = nested_data(check_in)
        queue = checkin_data.get("queue") or []
        queue_no = checkin_data.get("queueNo")

        acceptance = result["acceptance"]
        assert_condition(
            acceptance,
            "available_slot_query_passed",
            result_code(availability) == 0
            and 900002 in available_slot_ids
            and 900001 not in available_slot_ids,
        )
        assert_condition(
            acceptance,
            "full_slot_rejected",
            result_code(full_slot_reject) == 500
            and "full" in result_message(full_slot_reject).lower(),
        )
        assert_condition(
            acceptance,
            "booking_occupied_inventory",
            result_code(first_booking) == 0
            and bool(nested_data(first_booking).get("inventoryOccupied"))
            and int(first_slot_before.get("bookedCount", -1)) == 0
            and int(first_slot_after.get("bookedCount", -1)) == 1
            and int(first_slot_after.get("slotStatus", -1)) == 2,
        )
        assert_condition(
            acceptance,
            "cancel_released_inventory",
            result_code(cancel) == 0
            and bool(nested_data(cancel).get("released"))
            and int(cancel_slot_after.get("bookedCount", -1)) == 0
            and int(cancel_slot_after.get("slotStatus", -1)) == 1,
        )
        assert_condition(
            acceptance,
            "rebook_after_release",
            result_code(second_booking) == 0
            and int(second_slot_before.get("bookedCount", -1)) == 0
            and int(second_slot_after.get("bookedCount", -1)) == 1
            and int(second_slot_after.get("slotStatus", -1)) == 2,
        )
        assert_condition(
            acceptance,
            "checkin_entered_queue",
            result_code(check_in) == 0
            and isinstance(queue_no, int)
            and queue_no > 0
            and any(
                isinstance(item, dict)
                and int(item.get("appointmentId", -1)) == 900001
                and int(item.get("queueNo", -1)) == queue_no
                for item in queue
            ),
        )

        write_json(
            DOCS_DIR / "appointment-inventory-smoke.json",
            {
                "project_slug": PROJECT_SLUG,
                "feature": "appointment inventory control",
                "generated_at": now_ms(),
                "acceptance": {
                    "available_slot_query_passed": acceptance["available_slot_query_passed"],
                    "full_slot_rejected": acceptance["full_slot_rejected"],
                    "booking_occupied_inventory": acceptance["booking_occupied_inventory"],
                },
                "calls": {
                    "available_slots": availability,
                    "full_slot_reject": full_slot_reject,
                    "first_booking": first_booking,
                },
            },
        )
        write_json(
            DOCS_DIR / "appointment-cancel-release-smoke.json",
            {
                "project_slug": PROJECT_SLUG,
                "feature": "appointment cancel release",
                "generated_at": now_ms(),
                "acceptance": {
                    "booking_occupied_inventory": acceptance["booking_occupied_inventory"],
                    "cancel_released_inventory": acceptance["cancel_released_inventory"],
                    "rebook_after_release": acceptance["rebook_after_release"],
                },
                "calls": {
                    "first_booking": first_booking,
                    "cancel": cancel,
                    "second_booking": second_booking,
                },
            },
        )
        write_json(
            DOCS_DIR / "visit-queue-smoke.json",
            {
                "project_slug": PROJECT_SLUG,
                "feature": "visit queue ordered",
                "generated_at": now_ms(),
                "acceptance": {
                    "checkin_entered_queue": acceptance["checkin_entered_queue"],
                },
                "calls": {
                    "check_in": check_in,
                },
            },
        )
        write_json(
            DOCS_DIR / "doctor-schedule-availability-smoke.json",
            {
                "project_slug": PROJECT_SLUG,
                "feature": "doctor schedule availability",
                "generated_at": now_ms(),
                "acceptance": {
                    "available_slot_query_passed": acceptance["available_slot_query_passed"],
                },
                "calls": {
                    "available_slots": availability,
                },
            },
        )

        result["status"] = "success" if all(acceptance.values()) else "failed_acceptance"
        return result
    finally:
        if process is not None:
            result["checks"]["backend_stop"] = stop_backend_logged(process, stdout_handle, stderr_handle)
        result["finished_at"] = now_ms()
        update_build_log(result)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--java-home", default=r"C:\Users\kxm\.jdks\graalvm-jdk-17.0.12")
    parser.add_argument("--maven-cmd", default=r"F:\apache-maven-3.9.16-bin\bin\mvn.cmd")
    parser.add_argument("--mysql-cmd", default=default_mysql_cmd())
    parser.add_argument("--db-user", default="root")
    parser.add_argument("--db-password", default="041029")
    parser.add_argument("--port", type=int, default=18092)
    parser.add_argument("--startup-timeout", type=int, default=90)
    args = parser.parse_args()

    result = run_smoke(args)
    report_path = DOCS_DIR / "hospital-deep-smoke-report.json"
    write_json(report_path, result)
    print(json.dumps({"status": result["status"], "report": rel(report_path)}, ensure_ascii=False, indent=2))
    if result["status"] != "success":
        time.sleep(1)
    return 0 if result["status"] == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
