from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT_DIR / ".env"


@dataclass(frozen=True)
class AppConfig:
    base_url: str
    model: str
    api_key: str
    concurrency: int
    request_timeout: int
    max_retries: int
    port: int

    @property
    def has_api_key(self) -> bool:
        return bool(self.api_key.strip())

    def public_dict(self) -> dict:
        return {
            "base_url": self.base_url,
            "model": self.model,
            "concurrency": self.concurrency,
            "request_timeout": self.request_timeout,
            "max_retries": self.max_retries,
            "port": self.port,
            "has_api_key": self.has_api_key,
        }


def _read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            values[key] = value
    return values


def load_config() -> AppConfig:
    file_env = _read_env_file(ENV_PATH)

    def get(name: str, default: str = "") -> str:
        return os.environ.get(name) or file_env.get(name) or default

    return AppConfig(
        base_url=get("BASE_URL", "https://xunsuan.online").rstrip("/"),
        model=get("MODEL", "gpt-5.5"),
        api_key=get("API_KEY", ""),
        concurrency=max(1, int(get("CONCURRENCY", "3"))),
        request_timeout=max(30, int(get("REQUEST_TIMEOUT", "300"))),
        max_retries=max(0, int(get("MAX_RETRIES", "4"))),
        port=max(1, int(get("PORT", "8765"))),
    )
