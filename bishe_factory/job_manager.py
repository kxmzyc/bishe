from __future__ import annotations

import hashlib
import json
import re
import threading
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from bishe_factory.config import ROOT_DIR


JOB_DIR = ROOT_DIR / "order_center" / "jobs"

JobWorker = Callable[[dict[str, Any]], dict[str, Any]]

_lock = threading.RLock()


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _safe_slug(value: str, fallback: str = "job") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "-", value.strip())
    cleaned = cleaned.strip(".-")[:96]
    return cleaned or fallback


def _make_job_id(kind: str) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    seed = datetime.now().astimezone().isoformat(timespec="microseconds")
    digest = hashlib.sha1(f"{kind}|{seed}|{threading.get_ident()}".encode("utf-8")).hexdigest()[:8]
    return _safe_slug(f"{timestamp}_{kind}_{digest}", "job")


def _job_path(job_id: str) -> Path:
    safe_id = _safe_slug(job_id)
    if safe_id != job_id:
        raise ValueError("invalid job id")
    return JOB_DIR / f"{safe_id}.json"


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _write_job(job: dict[str, Any]) -> None:
    JOB_DIR.mkdir(parents=True, exist_ok=True)
    path = _job_path(str(job["job_id"]))
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp_path.replace(path)


def _update_job(job_id: str, **changes: Any) -> dict[str, Any]:
    with _lock:
        job = get_job(job_id)
        job.update(changes)
        job["updated_at"] = _now()
        _write_job(job)
        return job


def _finish_job(job_id: str, result: dict[str, Any]) -> None:
    result_status = str(result.get("status") or "completed")
    job_status = "failed" if result_status == "failed" else "completed"
    error = str(result.get("error") or "") if job_status == "failed" else ""
    _update_job(
        job_id,
        status=job_status,
        finished_at=_now(),
        result=result,
        error=error,
        order_id=result.get("order_id") or (result.get("order") or {}).get("order_id"),
        order_download_url=result.get("order_download_url") or (result.get("order") or {}).get("download_url"),
    )


def _fail_job(job_id: str, exc: BaseException) -> None:
    _update_job(
        job_id,
        status="failed",
        finished_at=_now(),
        error=str(exc),
        traceback=traceback.format_exc()[-4000:],
    )


def _run_job(job_id: str, payload: dict[str, Any], worker: JobWorker) -> None:
    _update_job(job_id, status="running", started_at=_now())
    try:
        _finish_job(job_id, worker(payload))
    except BaseException as exc:
        _fail_job(job_id, exc)


def submit_job(kind: str, payload: dict[str, Any], worker: JobWorker) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("request body must be a JSON object")

    job_id = _make_job_id(kind)
    now = _now()
    job: dict[str, Any] = {
        "job_id": job_id,
        "kind": kind,
        "status": "queued",
        "payload": payload,
        "result": None,
        "error": "",
        "traceback": "",
        "order_id": "",
        "order_download_url": "",
        "created_at": now,
        "updated_at": now,
        "started_at": "",
        "finished_at": "",
    }
    with _lock:
        _write_job(job)

    thread = threading.Thread(target=_run_job, args=(job_id, dict(payload), worker), daemon=True)
    thread.start()
    return get_job(job_id)


def list_jobs(limit: int = 50) -> list[dict[str, Any]]:
    with _lock:
        if not JOB_DIR.exists():
            return []
        jobs: list[dict[str, Any]] = []
        for path in sorted(JOB_DIR.glob("*.json"), reverse=True):
            jobs.append(_read_json(path))
            if len(jobs) >= limit:
                break
        return jobs


def get_job(job_id: str) -> dict[str, Any]:
    with _lock:
        path = _job_path(job_id)
        if not path.exists():
            raise FileNotFoundError(f"job not found: {job_id}")
        return _read_json(path)
