from __future__ import annotations

import asyncio
import json
import random
import re
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout

from .config import AppConfig, ROOT_DIR
from .prompts import CLASSIC_TOPICS, backend_messages, database_messages, save_prompt_text
from .validators import validate_backend, validate_sql


OUTPUT_DIR = ROOT_DIR / "output"
ALLOWED_OUTPUT_FILES = {"database.sql", "backend_core.md", "metadata.json", "prompt.txt", "schema.json"}


def safe_dir_name(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip()
    cleaned = re.sub(r"\s+", "", cleaned)
    return cleaned[:80] or "untitled"


def chat_completions_url(base_url: str) -> str:
    base = base_url.rstrip("/")
    if base.endswith("/chat/completions"):
        return base
    if base.endswith("/v1"):
        return f"{base}/chat/completions"
    return f"{base}/v1/chat/completions"


def now_ms() -> int:
    return int(time.time() * 1000)


def extract_sql(text: str) -> str:
    match = re.search(r"```sql\s*(.*?)```", text, flags=re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1).strip() + "\n"
    return text.strip() + "\n"


@dataclass
class GenerationTask:
    name: str
    dir_name: str
    database_status: str = "pending"
    backend_status: str = "pending"
    status: str = "pending"
    database_warnings: list[str] = field(default_factory=list)
    backend_warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    files: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "dir_name": self.dir_name,
            "status": self.status,
            "database_status": self.database_status,
            "backend_status": self.backend_status,
            "database_warnings": self.database_warnings,
            "backend_warnings": self.backend_warnings,
            "errors": self.errors,
            "files": self.files,
        }


class BatchRun:
    def __init__(self, config: AppConfig, topics: list[str] | None = None) -> None:
        self.id = uuid.uuid4().hex[:12]
        self.config = config
        self.topics = topics or CLASSIC_TOPICS
        self.tasks = [GenerationTask(name=t, dir_name=safe_dir_name(t)) for t in self.topics]
        self.status = "created"
        self.started_at: int | None = None
        self.finished_at: int | None = None
        self.events: list[dict[str, Any]] = []
        self._cancelled = False
        self._lock = asyncio.Lock()

    async def log(self, level: str, message: str, topic: str | None = None) -> None:
        async with self._lock:
            self.events.append(
                {
                    "ts": now_ms(),
                    "level": level,
                    "message": message,
                    "topic": topic,
                }
            )
            self.events = self.events[-300:]

    def cancel(self) -> None:
        self._cancelled = True

    def to_dict(self) -> dict[str, Any]:
        completed = sum(1 for t in self.tasks if t.status == "completed")
        failed = sum(1 for t in self.tasks if t.status == "failed")
        running = sum(1 for t in self.tasks if t.status == "running")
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
            "tasks": [t.to_dict() for t in self.tasks],
            "events": self.events,
        }


class FactoryEngine:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.current_run: BatchRun | None = None
        self.current_task: asyncio.Task | None = None

    def active(self) -> bool:
        return bool(self.current_task and not self.current_task.done())

    async def start(self, topics: list[str] | None = None) -> BatchRun:
        if self.active():
            raise RuntimeError("已有批量任务正在运行。")
        if not self.config.has_api_key:
            raise RuntimeError("缺少 API_KEY，请先在 .env 中填写。")

        self.current_run = BatchRun(self.config, topics)
        self.current_task = asyncio.create_task(self._run(self.current_run))
        return self.current_run

    async def stop(self) -> None:
        if self.current_run:
            self.current_run.cancel()
            await self.current_run.log("warn", "已收到停止请求，正在结束未开始的任务。")
        if self.current_task:
            self.current_task.cancel()

    async def _run(self, run: BatchRun) -> None:
        run.status = "running"
        run.started_at = now_ms()
        OUTPUT_DIR.mkdir(exist_ok=True)
        await run.log("info", f"批量任务启动，并发数 {run.config.concurrency}，主题数 {len(run.tasks)}。")

        timeout = ClientTimeout(total=run.config.request_timeout)
        semaphore = asyncio.Semaphore(run.config.concurrency)
        headers = {
            "Authorization": f"Bearer {run.config.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with ClientSession(timeout=timeout, headers=headers) as session:
                jobs = [self._process_topic(run, session, semaphore, task) for task in run.tasks]
                await asyncio.gather(*jobs)
            run.status = "cancelled" if run._cancelled else "completed"
        except asyncio.CancelledError:
            run.status = "cancelled"
            await run.log("warn", "批量任务已取消。")
        except Exception as exc:
            run.status = "failed"
            await run.log("error", f"批量任务异常终止：{exc}")
        finally:
            run.finished_at = now_ms()
            await run.log("info", f"批量任务结束：{run.status}。")

    async def _process_topic(
        self,
        run: BatchRun,
        session: ClientSession,
        semaphore: asyncio.Semaphore,
        task: GenerationTask,
    ) -> None:
        if run._cancelled:
            task.status = "cancelled"
            return

        task.status = "running"
        topic_dir = OUTPUT_DIR / task.dir_name
        topic_dir.mkdir(parents=True, exist_ok=True)
        (topic_dir / "prompt.txt").write_text(save_prompt_text(task.name), encoding="utf-8")
        task.files["prompt"] = str((topic_dir / "prompt.txt").relative_to(ROOT_DIR))
        await run.log("info", "开始生成数据库与核心后端。", task.name)

        database_job = self._generate_database(run, session, semaphore, task, topic_dir)
        backend_job = self._generate_backend(run, session, semaphore, task, topic_dir)
        await asyncio.gather(database_job, backend_job)

        task.status = "failed" if task.errors else "completed"
        metadata = {
            "topic": task.name,
            "dir_name": task.dir_name,
            "model": run.config.model,
            "base_url": run.config.base_url,
            "generated_at": now_ms(),
            "status": task.status,
            "database_warnings": task.database_warnings,
            "backend_warnings": task.backend_warnings,
            "errors": task.errors,
        }
        (topic_dir / "metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        task.files["metadata"] = str((topic_dir / "metadata.json").relative_to(ROOT_DIR))

        if task.errors:
            await run.log("error", f"生成完成但存在错误：{len(task.errors)} 个。", task.name)
        else:
            await run.log("ok", "生成完成。", task.name)

    async def _generate_database(
        self,
        run: BatchRun,
        session: ClientSession,
        semaphore: asyncio.Semaphore,
        task: GenerationTask,
        topic_dir: Path,
    ) -> None:
        task.database_status = "running"
        try:
            content = await self._request_with_retry(
                run,
                session,
                semaphore,
                database_messages(task.name),
                f"{task.name} / database",
            )
            sql = extract_sql(content)
            path = topic_dir / "database.sql"
            path.write_text(sql, encoding="utf-8")
            task.files["database"] = str(path.relative_to(ROOT_DIR))
            task.database_warnings = validate_sql(sql)
            task.database_status = "completed"
        except Exception as exc:
            task.database_status = "failed"
            task.errors.append(f"database: {exc}")

    async def _generate_backend(
        self,
        run: BatchRun,
        session: ClientSession,
        semaphore: asyncio.Semaphore,
        task: GenerationTask,
        topic_dir: Path,
    ) -> None:
        task.backend_status = "running"
        try:
            content = await self._request_with_retry(
                run,
                session,
                semaphore,
                backend_messages(task.name),
                f"{task.name} / backend",
            )
            path = topic_dir / "backend_core.md"
            path.write_text(content.strip() + "\n", encoding="utf-8")
            task.files["backend"] = str(path.relative_to(ROOT_DIR))
            task.backend_warnings = validate_backend(content)
            task.backend_status = "completed"
        except Exception as exc:
            task.backend_status = "failed"
            task.errors.append(f"backend: {exc}")

    async def _request_with_retry(
        self,
        run: BatchRun,
        session: ClientSession,
        semaphore: asyncio.Semaphore,
        messages: list[dict[str, str]],
        label: str,
    ) -> str:
        url = chat_completions_url(run.config.base_url)
        payload = {
            "model": run.config.model,
            "messages": messages,
            "temperature": 0.25,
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


def list_outputs() -> list[dict[str, Any]]:
    if not OUTPUT_DIR.exists():
        return []
    items: list[dict[str, Any]] = []
    for topic_dir in sorted(p for p in OUTPUT_DIR.iterdir() if p.is_dir()):
        files = []
        for name in sorted(ALLOWED_OUTPUT_FILES):
            path = topic_dir / name
            if path.exists():
                files.append(
                    {
                        "name": name,
                        "size": path.stat().st_size,
                        "path": str(path.relative_to(ROOT_DIR)),
                    }
                )
        items.append({"dir_name": topic_dir.name, "files": files})
    return items


def read_output_file(topic: str, filename: str) -> str:
    if filename not in ALLOWED_OUTPUT_FILES:
        raise FileNotFoundError("不允许读取该文件。")
    topic_dir = OUTPUT_DIR / safe_dir_name(topic)
    path = (topic_dir / filename).resolve()
    if not str(path).startswith(str(OUTPUT_DIR.resolve())) or not path.exists():
        raise FileNotFoundError("文件不存在。")
    return path.read_text(encoding="utf-8")
