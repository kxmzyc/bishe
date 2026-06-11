from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

from bishe_factory.backend_scaffold import GENERATED_DIR, scaffold_backend, slugify_system_name
from bishe_factory.config import ROOT_DIR, load_config
from bishe_factory.engine import FactoryEngine, OUTPUT_DIR, safe_dir_name
from bishe_factory.frontend_scaffold import scaffold_frontend
from bishe_factory.order_manager import create_delivery_order


GENERATED_DIR = ROOT_DIR / "generated_projects"
PIPELINE_DIR = ROOT_DIR / "pipeline_projects"
DEFAULT_TEMPLATE_SLUG = "online_exam_system"
MAVEN_CMD = Path("F:/apache-maven-3.9.16-bin/bin/mvn.cmd")
JAVA_HOME = Path("C:/Users/kxm/.jdks/graalvm-jdk-17.0.12")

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
TEXT_SUFFIXES = {".html", ".json", ".md", ".ts", ".vue", ".xml", ".yml", ".yaml"}

PIPELINE_STEPS = [
    ("topic_received", "Topic received"),
    ("slug_created", "Project slug created"),
    ("template_selected", "Template project selected"),
    ("project_copied", "Project files copied"),
    ("metadata_replaced", "Metadata replaced"),
    ("backend_prepared", "Backend prepared"),
    ("frontend_prepared", "Frontend prepared"),
    ("backend_compile", "Backend compile"),
    ("delivery_summary", "Delivery summary written"),
]

REAL_GENERATE_STEPS = [
    ("topic_received", "Topic received"),
    ("generation_mode", "Generation mode selected"),
    ("factory_output", "SQL and schema generated"),
    ("backend_scaffold", "Backend scaffold generated"),
    ("backend_compile", "Backend compile"),
    ("frontend_scaffold", "Frontend scaffold generated"),
    ("frontend_build", "Frontend build"),
    ("project_packaged", "Project copied to pipeline workspace"),
    ("delivery_summary", "Delivery summary written"),
]

PROTECTED_GENERATED_SLUGS = {
    "online_exam_system",
    "takeout_order_system",
    "lost_found_platform",
    "dormitory_management_system",
    "used_book_trade_system",
    "campus_forum_system",
    "library_borrow_system",
    "student_score_system",
    "campus_recruitment_system",
    "hospital_appointment_system",
}


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _safe_slug(value: str, fallback: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "-", value.lower().strip())
    cleaned = cleaned.strip(".-")
    cleaned = re.sub(r"-+", "-", cleaned)[:72]
    return cleaned or fallback


def _slug_from_topic(topic: str) -> str:
    digest = hashlib.sha1(topic.encode("utf-8")).hexdigest()[:8]
    return _safe_slug(topic, f"project-{digest}")


def _template_dir(slug: str) -> Path:
    safe_slug = _safe_slug(slug, DEFAULT_TEMPLATE_SLUG)
    if safe_slug != slug:
        raise ValueError("invalid template slug")
    project_dir = (GENERATED_DIR / safe_slug).resolve()
    generated_root = GENERATED_DIR.resolve()
    if generated_root not in project_dir.parents:
        raise ValueError("invalid template path")
    if not (project_dir / "manifest.json").exists():
        raise FileNotFoundError(f"template project not found: {slug}")
    return project_dir


def _ignore_copy_entries(_: str, names: list[str]) -> set[str]:
    ignored: set[str] = set()
    for name in names:
        if name in IGNORED_DIRS or Path(name).suffix.lower() in IGNORED_SUFFIXES:
            ignored.add(name)
    return ignored


def _replace_text(root: Path, replacements: dict[str, str]) -> int:
    count = 0
    for file_path in sorted(root.rglob("*")):
        if file_path.is_dir() or file_path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in IGNORED_DIRS for part in file_path.parts):
            continue
        try:
            text = file_path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            continue
        updated = text
        for old, new in replacements.items():
            if old:
                count += updated.count(old)
                updated = updated.replace(old, new)
        if updated != text:
            file_path.write_text(updated, encoding="utf-8")
    return count


def _patch_manifest(output_dir: Path, template_manifest: dict[str, Any], topic: str, output_slug: str) -> None:
    manifest = dict(template_manifest)
    manifest["topic"] = topic
    manifest["system_name"] = topic
    manifest["slug"] = output_slug
    manifest["pipeline"] = {
        "source_template_slug": template_manifest.get("slug") or DEFAULT_TEMPLATE_SLUG,
        "generated_at": _now(),
        "mode": "console_new_project_pipeline",
    }
    manifest["backend_dir"] = str((output_dir / "backend").relative_to(ROOT_DIR))
    manifest["frontend_dir"] = str((output_dir / "frontend").relative_to(ROOT_DIR))
    _write_json(output_dir / "manifest.json", manifest)


def _patch_backend(output_dir: Path, output_slug: str) -> None:
    pom_path = output_dir / "backend" / "pom.xml"
    if not pom_path.exists():
        return
    text = pom_path.read_text(encoding="utf-8-sig")
    text = re.sub(
        r"<artifactId>[^<]+-backend</artifactId>",
        f"<artifactId>{output_slug}-backend</artifactId>",
        text,
        count=1,
    )
    pom_path.write_text(text, encoding="utf-8")


def _patch_frontend(output_dir: Path, output_slug: str) -> None:
    package_path = output_dir / "frontend" / "package.json"
    if not package_path.exists():
        return
    package = _read_json(package_path)
    package["name"] = f"{output_slug}-frontend"
    _write_json(package_path, package)


def _compile_backend(backend_dir: Path) -> dict[str, Any]:
    mvn = str(MAVEN_CMD) if MAVEN_CMD.exists() else "mvn.cmd"
    env = os.environ.copy()
    if JAVA_HOME.exists():
        env["JAVA_HOME"] = str(JAVA_HOME)
        env["Path"] = f"{JAVA_HOME / 'bin'};{env.get('Path', '')}"
    started_at = _now()
    result = subprocess.run(
        [mvn, "clean", "compile", "-q"],
        cwd=backend_dir,
        env=env,
        capture_output=True,
        text=True,
        timeout=240,
    )
    return {
        "command": "mvn clean compile -q",
        "started_at": started_at,
        "finished_at": _now(),
        "status": "success" if result.returncode == 0 else "failed",
        "returncode": result.returncode,
        "stdout": result.stdout[-4000:],
        "stderr": result.stderr[-4000:],
    }


def _initial_statuses(steps: list[tuple[str, str]] | None = None) -> list[dict[str, Any]]:
    source = steps or PIPELINE_STEPS
    return [
        {
            "key": key,
            "label": label,
            "status": "pending",
            "detail": "",
            "started_at": "",
            "finished_at": "",
        }
        for key, label in source
    ]


def _mark(statuses: list[dict[str, Any]], key: str, status: str, detail: str) -> None:
    for item in statuses:
        if item["key"] == key:
            if status == "running":
                item["started_at"] = _now()
            else:
                item["finished_at"] = _now()
                if not item["started_at"]:
                    item["started_at"] = item["finished_at"]
            item["status"] = status
            item["detail"] = detail
            return
    raise KeyError(key)


def _run_command(
    command: list[str],
    cwd: Path,
    timeout: int,
    env: dict[str, str] | None = None,
) -> dict[str, Any]:
    started_at = _now()
    try:
        completed = subprocess.run(
            command,
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "command": " ".join(command),
            "started_at": started_at,
            "finished_at": _now(),
            "status": "success" if completed.returncode == 0 else "failed",
            "returncode": completed.returncode,
            "stdout": (completed.stdout or "")[-4000:],
            "stderr": (completed.stderr or "")[-4000:],
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "command": " ".join(command),
            "started_at": started_at,
            "finished_at": _now(),
            "status": "timeout",
            "returncode": None,
            "stdout": str(exc.stdout or "")[-4000:],
            "stderr": str(exc.stderr or "")[-4000:],
        }


async def _generate_factory_output(topic: str) -> dict[str, Any]:
    config = load_config()
    engine = FactoryEngine(config)
    run = await engine.start(topics=[topic])
    if engine.current_task:
        await engine.current_task
    return run.to_dict()


def _java_env() -> dict[str, str]:
    env = os.environ.copy()
    if JAVA_HOME.exists():
        env["JAVA_HOME"] = str(JAVA_HOME)
        env["Path"] = f"{JAVA_HOME / 'bin'};{env.get('Path', '')}"
    return env


def _ensure_frontend_dependencies(frontend_dir: Path) -> dict[str, Any]:
    target = frontend_dir / "node_modules"
    if target.exists():
        return {"status": "success", "mode": "existing"}
    source = GENERATED_DIR / DEFAULT_TEMPLATE_SLUG / "frontend" / "node_modules"
    if os.name == "nt" and source.exists():
        result = _run_command(["cmd", "/c", "mklink", "/J", str(target), str(source)], frontend_dir, timeout=30)
        result["mode"] = "junction"
        return result
    return _run_command(["npm.cmd" if os.name == "nt" else "npm", "install"], frontend_dir, timeout=300)


def _build_frontend(frontend_dir: Path) -> dict[str, Any]:
    deps = _ensure_frontend_dependencies(frontend_dir)
    if deps["status"] != "success":
        return {"status": "failed", "dependency_step": deps}
    env = os.environ.copy()
    env["NODE_PATH"] = str(frontend_dir / "node_modules")
    build = _run_command(["npm.cmd" if os.name == "nt" else "npm", "run", "build"], frontend_dir, timeout=240, env=env)
    build["dependency_step"] = deps
    return build


def _copy_generated_project_to_pipeline(generated_dir: Path, output_slug: str) -> Path:
    output_dir = (PIPELINE_DIR / output_slug).resolve()
    pipeline_root = PIPELINE_DIR.resolve()
    if pipeline_root not in output_dir.parents:
        raise ValueError("invalid pipeline output path")
    PIPELINE_DIR.mkdir(parents=True, exist_ok=True)
    if output_dir.exists():
        shutil.rmtree(output_dir)
    shutil.copytree(generated_dir, output_dir)
    return output_dir


def _write_pipeline_manifest_paths(output_dir: Path, mode: str) -> None:
    manifest_path = output_dir / "manifest.json"
    if not manifest_path.exists():
        return
    manifest = _read_json(manifest_path)
    manifest["pipeline"] = {
        "mode": mode,
        "generated_at": _now(),
    }
    manifest["backend_dir"] = str((output_dir / "backend").relative_to(ROOT_DIR))
    manifest["frontend_dir"] = str((output_dir / "frontend").relative_to(ROOT_DIR))
    _write_json(manifest_path, manifest)


def _failed_pipeline_summary(
    *,
    topic: str,
    pipeline_mode: str,
    statuses: list[dict[str, Any]],
    error: str,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    digest = hashlib.sha1(f"{topic}|{pipeline_mode}|{_now()}".encode("utf-8")).hexdigest()[:8]
    output_slug = _safe_slug(f"failed-{pipeline_mode}-{digest}", "failed-pipeline")
    output_dir = (PIPELINE_DIR / output_slug).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "topic": topic,
        "status": "failed",
        "pipeline_mode": pipeline_mode,
        "output_slug": output_slug,
        "output_dir": str(output_dir.relative_to(ROOT_DIR)),
        "created_at": _now(),
        "statuses": statuses,
        "error": error,
        "metadata": metadata or {},
    }
    _write_json(output_dir / "pipeline-info.json", summary)
    (output_dir / "PIPELINE_FAILED.md").write_text(
        "\n".join(
            [
                "# Pipeline Failed",
                "",
                f"- Topic: {topic}",
                f"- Mode: {pipeline_mode}",
                f"- Error: {error}",
                f"- Created At: {summary['created_at']}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    order = create_delivery_order(
        kind=f"new_project_pipeline_{pipeline_mode}",
        title=f"Failed New Project Pipeline {topic}",
        source_dir=output_dir,
        package_name=output_slug,
        status="failed",
        project_name=topic,
        metadata={
            "pipeline_mode": pipeline_mode,
            "status_count": len(statuses),
            "error": error,
            **(metadata or {}),
        },
    )
    summary["order_id"] = order["order_id"]
    summary["order_download_url"] = order["download_url"]
    summary["order"] = order
    _write_json(output_dir / "pipeline-info.json", summary)
    return summary


def _run_real_generate_pipeline(payload: dict[str, Any]) -> dict[str, Any]:
    statuses = _initial_statuses(REAL_GENERATE_STEPS)
    topic = str(payload.get("topic") or "").strip()
    if not topic:
        raise ValueError("topic is required")

    _mark(statuses, "topic_received", "completed", topic)
    _mark(statuses, "generation_mode", "completed", "real_generate")

    _mark(statuses, "factory_output", "running", "FactoryEngine.start(topics=[topic])")
    factory_result = asyncio.run(_generate_factory_output(topic))
    factory_task = (factory_result.get("tasks") or [{}])[0]
    if factory_result.get("status") != "completed" or factory_task.get("status") != "completed":
        _mark(statuses, "factory_output", "failed", json.dumps(factory_task.get("errors") or [], ensure_ascii=False))
        return _failed_pipeline_summary(
            topic=topic,
            pipeline_mode="real_generate",
            statuses=statuses,
            error="factory output generation failed",
            metadata={"factory_result": factory_result},
        )
    _mark(statuses, "factory_output", "completed", str(OUTPUT_DIR / safe_dir_name(topic)))

    schema = _read_json(OUTPUT_DIR / safe_dir_name(topic) / "schema.json")
    temp_slug = slugify_system_name(str(schema.get("system_name") or topic))
    temp_project_dir = GENERATED_DIR / temp_slug
    if temp_slug in PROTECTED_GENERATED_SLUGS or temp_project_dir.exists():
        _mark(statuses, "backend_scaffold", "failed", f"generated slug already exists: {temp_slug}")
        return _failed_pipeline_summary(
            topic=topic,
            pipeline_mode="real_generate",
            statuses=statuses,
            error=f"generated slug already exists: {temp_slug}",
        )

    _mark(statuses, "backend_scaffold", "running", "scaffold_backend")
    backend_result = scaffold_backend(topic, compile_project=True, java_home=str(JAVA_HOME) if JAVA_HOME.exists() else None)
    manifest = backend_result["manifest"]
    _mark(statuses, "backend_scaffold", "completed", str(manifest.get("backend_dir")))

    compile_result = backend_result.get("build") or {}
    _mark(
        statuses,
        "backend_compile",
        "completed" if compile_result.get("status") == "success" else "failed",
        f"returncode={compile_result.get('returncode')}",
    )
    if compile_result.get("status") != "success":
        return _failed_pipeline_summary(
            topic=topic,
            pipeline_mode="real_generate",
            statuses=statuses,
            error="backend compile failed",
            metadata={"backend_compile": compile_result},
        )

    _mark(statuses, "frontend_scaffold", "running", "scaffold_frontend")
    frontend_manifest = scaffold_frontend(topic)
    generated_dir = GENERATED_DIR / str(frontend_manifest["slug"])
    _mark(statuses, "frontend_scaffold", "completed", str(frontend_manifest.get("frontend_dir")))

    output_slug = _safe_slug(f"{frontend_manifest['slug']}-real-{hashlib.sha1(_now().encode('utf-8')).hexdigest()[:8]}", "real-project")
    output_dir = _copy_generated_project_to_pipeline(generated_dir, output_slug)
    _write_pipeline_manifest_paths(output_dir, "real_generate")
    _mark(statuses, "project_packaged", "completed", str(output_dir.relative_to(ROOT_DIR)))

    _mark(statuses, "frontend_build", "running", "npm run build")
    frontend_build = _build_frontend(output_dir / "frontend")
    _mark(
        statuses,
        "frontend_build",
        "completed" if frontend_build.get("status") == "success" else "failed",
        f"returncode={frontend_build.get('returncode')}",
    )
    if frontend_build.get("status") != "success":
        return _failed_pipeline_summary(
            topic=topic,
            pipeline_mode="real_generate",
            statuses=statuses,
            error="frontend build failed",
            metadata={"frontend_build": frontend_build},
        )

    if generated_dir.exists() and generated_dir not in [GENERATED_DIR / slug for slug in PROTECTED_GENERATED_SLUGS]:
        shutil.rmtree(generated_dir)

    _mark(statuses, "delivery_summary", "completed", "pipeline-info.json written")
    summary = {
        "topic": topic,
        "status": "completed",
        "pipeline_mode": "real_generate",
        "output_slug": output_slug,
        "output_dir": str(output_dir.relative_to(ROOT_DIR)),
        "temporary_generated_slug": temp_slug,
        "created_at": _now(),
        "statuses": statuses,
        "backend_compile": compile_result,
        "frontend_build": frontend_build,
    }
    _write_json(output_dir / "pipeline-info.json", summary)
    _write_json(output_dir / "build_log.json", {"backend": compile_result, "frontend": frontend_build})
    order = create_delivery_order(
        kind="new_project_pipeline_real",
        title=f"Real New Project Pipeline {topic}",
        source_dir=output_dir,
        package_name=output_slug,
        status="completed",
        project_name=topic,
        metadata={
            "output_slug": output_slug,
            "pipeline_mode": "real_generate",
            "status_count": len(statuses),
            "backend_compile": compile_result.get("status"),
            "frontend_build": frontend_build.get("status"),
        },
    )
    summary["order_id"] = order["order_id"]
    summary["order_download_url"] = order["download_url"]
    summary["order"] = order
    _write_json(output_dir / "pipeline-info.json", summary)
    return summary


def _run_template_copy_pipeline(payload: dict[str, Any]) -> dict[str, Any]:
    statuses = _initial_statuses()
    topic = str(payload.get("topic") or "").strip()
    template_slug = str(payload.get("template_slug") or DEFAULT_TEMPLATE_SLUG).strip()
    if not topic:
        raise ValueError("topic is required")

    _mark(statuses, "topic_received", "completed", topic)
    base_slug = _slug_from_topic(topic)
    digest = hashlib.sha1(f"{topic}|{_now()}".encode("utf-8")).hexdigest()[:8]
    output_slug = _safe_slug(f"{base_slug}-{digest}", f"project-{digest}")
    output_dir = (PIPELINE_DIR / output_slug).resolve()
    pipeline_root = PIPELINE_DIR.resolve()
    if pipeline_root not in output_dir.parents:
        raise ValueError("invalid pipeline output path")
    _mark(statuses, "slug_created", "completed", output_slug)

    template_dir = _template_dir(template_slug)
    template_manifest = _read_json(template_dir / "manifest.json")
    _mark(statuses, "template_selected", "completed", template_slug)

    PIPELINE_DIR.mkdir(parents=True, exist_ok=True)
    if output_dir.exists():
        shutil.rmtree(output_dir)
    shutil.copytree(template_dir, output_dir, ignore=_ignore_copy_entries)
    _mark(statuses, "project_copied", "completed", str(output_dir.relative_to(ROOT_DIR)))

    old_names = {
        str(template_manifest.get("system_name") or ""),
        str(template_manifest.get("topic") or ""),
    }
    replacements = {old_name: topic for old_name in old_names if old_name}
    replacement_count = _replace_text(output_dir, replacements)
    _patch_manifest(output_dir, template_manifest, topic, output_slug)
    _mark(statuses, "metadata_replaced", "completed", f"{replacement_count} text replacements")

    _patch_backend(output_dir, output_slug)
    _mark(statuses, "backend_prepared", "completed", "pom.xml artifactId updated")

    _patch_frontend(output_dir, output_slug)
    _mark(statuses, "frontend_prepared", "completed", "package.json name updated")

    _mark(statuses, "backend_compile", "running", "mvn clean compile -q")
    compile_result = _compile_backend(output_dir / "backend")
    _mark(
        statuses,
        "backend_compile",
        compile_result["status"],
        f"returncode={compile_result['returncode']}",
    )

    _mark(statuses, "delivery_summary", "completed", "pipeline-info.json written")
    summary = {
        "topic": topic,
        "output_slug": output_slug,
        "output_dir": str(output_dir.relative_to(ROOT_DIR)),
        "template_slug": template_slug,
        "created_at": _now(),
        "statuses": statuses,
        "backend_compile": compile_result,
    }
    _write_json(output_dir / "pipeline-info.json", summary)
    _write_json(output_dir / "build_log.json", {"backend": compile_result})
    summary["status"] = "completed" if compile_result["status"] == "success" else "failed"
    order = create_delivery_order(
        kind="new_project_pipeline",
        title=f"New Project Pipeline {topic}",
        source_dir=output_dir,
        package_name=output_slug,
        status=summary["status"],
        project_name=topic,
        source_project_slug=template_slug,
        metadata={
            "output_slug": output_slug,
            "template_slug": template_slug,
            "status_count": len(statuses),
            "backend_compile": compile_result["status"],
        },
    )
    summary["order_id"] = order["order_id"]
    summary["order_download_url"] = order["download_url"]
    summary["order"] = order
    _write_json(output_dir / "pipeline-info.json", summary)
    return summary


def run_new_project_pipeline(payload: dict[str, Any]) -> dict[str, Any]:
    pipeline_mode = str(payload.get("pipeline_mode") or "template_copy").strip()
    if pipeline_mode in {"real_generate", "generate"}:
        return _run_real_generate_pipeline(payload)
    return _run_template_copy_pipeline(payload)
