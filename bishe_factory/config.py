from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT_DIR / ".env"
ENV_KEYS = ("BASE_URL", "MODEL", "API_KEY", "CONCURRENCY", "REQUEST_TIMEOUT", "MAX_RETRIES", "PORT")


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
            "api_key_hint": _mask_api_key(self.api_key),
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


def _mask_api_key(value: str) -> str:
    stripped = value.strip()
    if not stripped:
        return ""
    if len(stripped) <= 8:
        return "已保存"
    return f"已保存，末尾 {stripped[-4:]}"


def _parse_int(name: str, value: Any, *, minimum: int, maximum: int) -> int:
    try:
        parsed = int(str(value).strip())
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} 必须是数字") from exc
    if parsed < minimum or parsed > maximum:
        raise ValueError(f"{name} 必须在 {minimum} 到 {maximum} 之间")
    return parsed


def _clean_base_url(value: Any) -> str:
    base_url = str(value or "").strip().rstrip("/")
    if not base_url:
        raise ValueError("接口地址不能为空")
    if not base_url.startswith(("http://", "https://")):
        raise ValueError("接口地址必须以 http:// 或 https:// 开头")
    return base_url


def _env_line(key: str, value: str) -> str:
    return f"{key}={value}"


def save_config_values(values: dict[str, Any]) -> AppConfig:
    current = _read_env_file(ENV_PATH)

    base_url = _clean_base_url(values.get("base_url", current.get("BASE_URL", "https://xunsuan.online")))
    model = str(values.get("model", current.get("MODEL", "gpt-5.5")) or "").strip()
    if not model:
        raise ValueError("模型名称不能为空")

    raw_api_key = values.get("api_key")
    if raw_api_key is None or str(raw_api_key).strip() == "":
        api_key = current.get("API_KEY", "")
    else:
        api_key = str(raw_api_key).strip()

    config = AppConfig(
        base_url=base_url,
        model=model,
        api_key=api_key,
        concurrency=_parse_int("并发数", values.get("concurrency", current.get("CONCURRENCY", "3")), minimum=1, maximum=20),
        request_timeout=_parse_int(
            "请求超时",
            values.get("request_timeout", current.get("REQUEST_TIMEOUT", "300")),
            minimum=30,
            maximum=3600,
        ),
        max_retries=_parse_int("重试次数", values.get("max_retries", current.get("MAX_RETRIES", "4")), minimum=0, maximum=10),
        port=_parse_int("控制台端口", values.get("port", current.get("PORT", "8765")), minimum=1, maximum=65535),
    )

    next_values = {
        "BASE_URL": config.base_url,
        "MODEL": config.model,
        "API_KEY": config.api_key,
        "CONCURRENCY": str(config.concurrency),
        "REQUEST_TIMEOUT": str(config.request_timeout),
        "MAX_RETRIES": str(config.max_retries),
        "PORT": str(config.port),
    }
    ENV_PATH.write_text("\n".join(_env_line(key, next_values[key]) for key in ENV_KEYS) + "\n", encoding="utf-8")
    return config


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
