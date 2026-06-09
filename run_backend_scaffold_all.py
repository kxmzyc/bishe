from __future__ import annotations

import argparse
import json
import time
import traceback
from pathlib import Path
from typing import Any

from bishe_factory.backend_scaffold import (
    GENERATED_DIR,
    compile_backend,
    slugify_system_name,
    write_backend_project,
    write_text,
)
from bishe_factory.config import ROOT_DIR
from bishe_factory.engine import OUTPUT_DIR


SUMMARY_PATH = GENERATED_DIR / "backend_scaffold_summary.json"


def load_topics() -> list[str]:
    topics: list[str] = []
    if not OUTPUT_DIR.exists():
        return topics
    for schema_path in sorted(OUTPUT_DIR.glob("*/schema.json")):
        schema = json.loads(schema_path.read_text(encoding="utf-8-sig"))
        topics.append(str(schema.get("system_name") or schema_path.parent.name))
    return topics


def failure_log(slug: str, exc: BaseException) -> dict[str, Any]:
    project_dir = GENERATED_DIR / slug
    log = {
        "target": str((project_dir / "backend").relative_to(ROOT_DIR)),
        "command": "python scaffold generation",
        "java_home": "",
        "started_at": int(time.time() * 1000),
        "finished_at": int(time.time() * 1000),
        "status": "failed",
        "returncode": None,
        "stdout": "",
        "stderr": "".join(traceback.format_exception_only(type(exc), exc)).strip(),
    }
    write_text(project_dir / "build_log.json", json.dumps({"backend": log}, ensure_ascii=False, indent=2))
    return log


def run_one(topic: str, java_home: str | None) -> dict[str, Any]:
    started_at = int(time.time() * 1000)
    try:
        manifest = write_backend_project(topic)
        build = compile_backend(str(manifest["slug"]), java_home=java_home)
        return {
            "topic": topic,
            "system_name": manifest["system_name"],
            "slug": manifest["slug"],
            "tables": manifest["tables"],
            "status": build["status"],
            "returncode": build["returncode"],
            "error": (build.get("stderr") or build.get("stdout") or "").strip()[:500],
            "started_at": started_at,
            "finished_at": build["finished_at"],
        }
    except Exception as exc:
        slug = slugify_system_name(topic)
        build = failure_log(slug, exc)
        return {
            "topic": topic,
            "system_name": topic,
            "slug": slug,
            "tables": None,
            "status": "failed",
            "returncode": None,
            "error": build["stderr"],
            "started_at": started_at,
            "finished_at": build["finished_at"],
        }


def write_summary(results: list[dict[str, Any]]) -> None:
    summary = {
        "generated_at": int(time.time() * 1000),
        "total": len(results),
        "success": sum(1 for item in results if item["status"] == "success"),
        "failed": sum(1 for item in results if item["status"] == "failed"),
        "blocked": sum(1 for item in results if item["status"] == "blocked"),
        "results": results,
    }
    write_text(SUMMARY_PATH, json.dumps(summary, ensure_ascii=False, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--java-home", default=r"C:\Users\kxm\.jdks\graalvm-jdk-17.0.12")
    parser.add_argument("--only", action="append", help="只运行指定项目名，可重复传入")
    args = parser.parse_args()

    topics = args.only or load_topics()
    results: list[dict[str, Any]] = []
    for index, topic in enumerate(topics, start=1):
        print(f"[{index}/{len(topics)}] {topic}")
        result = run_one(topic, java_home=args.java_home)
        results.append(result)
        print(f"  slug={result['slug']} tables={result['tables']} status={result['status']}")
        write_summary(results)

    write_summary(results)
    failed = [item for item in results if item["status"] == "failed"]
    blocked = [item for item in results if item["status"] == "blocked"]
    return 1 if failed else 0 if not blocked else 2


if __name__ == "__main__":
    raise SystemExit(main())
