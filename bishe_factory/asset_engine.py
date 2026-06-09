from __future__ import annotations

import asyncio
import json
import random
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout

from .component_prompts import component_messages, get_component_specs
from .config import AppConfig, ROOT_DIR
from .engine import chat_completions_url, safe_dir_name


ASSET_DIR = ROOT_DIR / "component_library"
ALLOWED_ASSET_FILES = {"artifact.md", "metadata.json", "prompt.txt"}


def now_ms() -> int:
    return int(time.time() * 1000)


@dataclass
class AssetTask:
    slug: str
    name: str
    filename: str
    requirements: list[str]
    status: str = "pending"
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    files: dict[str, str] = field(default_factory=dict)

    @property
    def dir_name(self) -> str:
        return safe_dir_name(self.slug)

    def to_dict(self) -> dict[str, Any]:
        return {
            "slug": self.slug,
            "name": self.name,
            "dir_name": self.dir_name,
            "status": self.status,
            "artifact_status": self.status,
            "warnings": self.warnings,
            "errors": self.errors,
            "files": self.files,
        }


class AssetRun:
    def __init__(self, config: AppConfig, slugs: list[str] | None = None) -> None:
        specs = get_component_specs()
        if slugs:
            allowed = set(slugs)
            specs = [spec for spec in specs if str(spec["slug"]) in allowed]

        self.id = uuid.uuid4().hex[:12]
        self.config = config
        self.tasks = [
            AssetTask(
                slug=str(spec["slug"]),
                name=str(spec["name"]),
                filename=str(spec["filename"]),
                requirements=list(spec["requirements"]),
            )
            for spec in specs
        ]
        self.status = "created"
        self.started_at: int | None = None
        self.finished_at: int | None = None
        self.events: list[dict[str, Any]] = []
        self._cancelled = False
        self._lock = asyncio.Lock()

    async def log(self, level: str, message: str, topic: str | None = None) -> None:
        async with self._lock:
            self.events.append({"ts": now_ms(), "level": level, "message": message, "topic": topic})
            self.events = self.events[-300:]

    def cancel(self) -> None:
        self._cancelled = True

    def to_dict(self) -> dict[str, Any]:
        completed = sum(1 for task in self.tasks if task.status == "completed")
        failed = sum(1 for task in self.tasks if task.status == "failed")
        running = sum(1 for task in self.tasks if task.status == "running")
        return {
            "id": self.id,
            "status": self.status,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "config": self.config.public_dict(),
            "totals": {
                "topics": len(self.tasks),
                "completed": completed,
                "failed": failed,
                "running": running,
            },
            "tasks": [task.to_dict() for task in self.tasks],
            "events": self.events,
        }


class AssetEngine:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.current_run: AssetRun | None = None
        self.current_task: asyncio.Task | None = None

    def active(self) -> bool:
        return bool(self.current_task and not self.current_task.done())

    async def start(self, slugs: list[str] | None = None) -> AssetRun:
        if self.active():
            raise RuntimeError("已有组件库任务正在运行。")
        if not self.config.has_api_key:
            raise RuntimeError("缺少 API_KEY，请先在 .env 中填写。")
        self.current_run = AssetRun(self.config, slugs)
        self.current_task = asyncio.create_task(self._run(self.current_run))
        return self.current_run

    async def stop(self) -> None:
        if self.current_run:
            self.current_run.cancel()
            await self.current_run.log("warn", "已收到停止请求。")
        if self.current_task:
            self.current_task.cancel()

    async def _run(self, run: AssetRun) -> None:
        run.status = "running"
        run.started_at = now_ms()
        ASSET_DIR.mkdir(exist_ok=True)
        await run.log("info", f"组件库任务启动，并发数 {run.config.concurrency}，组件数 {len(run.tasks)}。")

        timeout = ClientTimeout(total=run.config.request_timeout)
        headers = {
            "Authorization": f"Bearer {run.config.api_key}",
            "Content-Type": "application/json",
        }
        semaphore = asyncio.Semaphore(run.config.concurrency)

        try:
            async with ClientSession(timeout=timeout, headers=headers) as session:
                await asyncio.gather(
                    *[self._process_asset(run, session, semaphore, task) for task in run.tasks]
                )
            run.status = "cancelled" if run._cancelled else "completed"
        except asyncio.CancelledError:
            run.status = "cancelled"
            await run.log("warn", "组件库任务已取消。")
        except Exception as exc:
            run.status = "failed"
            await run.log("error", f"组件库任务异常终止：{exc}")
        finally:
            run.finished_at = now_ms()
            await run.log("info", f"组件库任务结束：{run.status}。")

    async def _process_asset(
        self,
        run: AssetRun,
        session: ClientSession,
        semaphore: asyncio.Semaphore,
        task: AssetTask,
    ) -> None:
        if run._cancelled:
            task.status = "cancelled"
            return

        task.status = "running"
        asset_dir = ASSET_DIR / task.dir_name
        asset_dir.mkdir(parents=True, exist_ok=True)
        spec = next(spec for spec in get_component_specs() if spec["slug"] == task.slug)
        prompt_text = str(spec["prompt"]).strip() + "\n"
        (asset_dir / "prompt.txt").write_text(prompt_text, encoding="utf-8")
        task.files["prompt"] = str((asset_dir / "prompt.txt").relative_to(ROOT_DIR))

        try:
            content = await self._request_with_retry(
                run,
                session,
                semaphore,
                component_messages(spec),
                task.name,
            )
            artifact_path = asset_dir / "artifact.md"
            artifact_path.write_text(content.strip() + "\n", encoding="utf-8")
            task.files["artifact"] = str(artifact_path.relative_to(ROOT_DIR))
            task.warnings = validate_asset(content, task.requirements)
            task.status = "completed"
            await run.log("ok", "组件生成完成。", task.name)
        except Exception as exc:
            task.status = "failed"
            task.errors.append(str(exc))
            await run.log("error", f"组件生成失败：{exc}", task.name)

        metadata = {
            "slug": task.slug,
            "name": task.name,
            "model": run.config.model,
            "base_url": run.config.base_url,
            "generated_at": now_ms(),
            "status": task.status,
            "warnings": task.warnings,
            "errors": task.errors,
        }
        metadata_path = asset_dir / "metadata.json"
        metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        task.files["metadata"] = str(metadata_path.relative_to(ROOT_DIR))

    async def _request_with_retry(
        self,
        run: AssetRun,
        session: ClientSession,
        semaphore: asyncio.Semaphore,
        messages: list[dict[str, str]],
        label: str,
    ) -> str:
        url = chat_completions_url(run.config.base_url)
        payload = {
            "model": run.config.model,
            "messages": messages,
            "temperature": 0.2,
            "stream": False,
        }

        last_error: Exception | None = None
        for attempt in range(run.config.max_retries + 1):
            if run._cancelled:
                raise RuntimeError("任务已取消")
            try:
                async with semaphore:
                    await run.log("info", f"请求 API：{label}，第 {attempt + 1} 次。")
                    async with session.post(url, json=payload) as response:
                        text = await response.text()
                        if response.status >= 400:
                            raise RuntimeError(f"HTTP {response.status}: {text[:500]}")
                        data = json.loads(text)
                        content = (
                            data.get("choices", [{}])[0]
                            .get("message", {})
                            .get("content", "")
                        )
                        if not content.strip():
                            raise RuntimeError("API 返回为空内容")
                        return content
            except (ClientError, asyncio.TimeoutError, json.JSONDecodeError, RuntimeError) as exc:
                last_error = exc
                if attempt >= run.config.max_retries:
                    break
                delay = min(60.0, 2**attempt + random.random())
                await run.log("warn", f"{label} 请求失败，{delay:.1f}s 后重试：{exc}")
                await asyncio.sleep(delay)

        raise RuntimeError(str(last_error) if last_error else "未知 API 错误")


def validate_asset(content: str, requirements: list[str]) -> list[str]:
    warnings: list[str] = []
    for keyword in requirements:
        if keyword.lower() not in content.lower():
            warnings.append(f"未检测到关键内容：{keyword}")
    if "```" not in content:
        warnings.append("未检测到 Markdown 代码块。")
    return warnings


def list_assets() -> list[dict[str, Any]]:
    if not ASSET_DIR.exists():
        return []
    items: list[dict[str, Any]] = []
    for asset_dir in sorted(path for path in ASSET_DIR.iterdir() if path.is_dir()):
        files = []
        for name in sorted(ALLOWED_ASSET_FILES):
            path = asset_dir / name
            if path.exists():
                files.append(
                    {
                        "name": name,
                        "size": path.stat().st_size,
                        "path": str(path.relative_to(ROOT_DIR)),
                    }
                )
        items.append({"dir_name": asset_dir.name, "files": files})
    return items


def read_asset_file(slug: str, filename: str) -> str:
    if filename not in ALLOWED_ASSET_FILES:
        raise FileNotFoundError("不允许读取该文件。")
    path = (ASSET_DIR / safe_dir_name(slug) / filename).resolve()
    if not str(path).startswith(str(ASSET_DIR.resolve())) or not path.exists():
        raise FileNotFoundError("文件不存在。")
    return path.read_text(encoding="utf-8")
