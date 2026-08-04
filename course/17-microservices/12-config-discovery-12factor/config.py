"""Environment-driven configuration with validation at startup."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from urllib.parse import urlparse


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Settings:
    service_name: str
    port: int
    tickets_url: str
    triage_url: str
    redis_url: str
    request_timeout_s: float = 5.0
    feature_auto_triage: bool = False
    api_token: str = field(default="", repr=False)  # secret: never in repr or logs


def _url(env: Mapping[str, str], key: str, schemes: tuple[str, ...] = ("http", "https")) -> str:
    value = env.get(key, "")
    parsed = urlparse(value)
    if parsed.scheme not in schemes or not parsed.netloc:
        raise ConfigError(f"{key} must be a {'/'.join(schemes)} URL, got {value!r}")
    return value


def _bool(raw: str, key: str) -> bool:
    low = raw.strip().lower()
    if low in {"1", "true", "yes", "on"}:
        return True
    if low in {"0", "false", "no", "off", ""}:
        return False
    raise ConfigError(f"{key} must be a boolean, got {raw!r}")


def load_settings(env: Mapping[str, str]) -> Settings:
    missing = [
        k for k in ("SERVICE_NAME", "TICKETS_URL", "TRIAGE_URL", "REDIS_URL") if not env.get(k)
    ]
    if missing:
        raise ConfigError(f"missing required settings: {', '.join(missing)}")
    try:
        port = int(env.get("PORT", "8000"))
        timeout = float(env.get("REQUEST_TIMEOUT_S", "5"))
    except ValueError as exc:
        raise ConfigError(f"invalid number: {exc}") from exc
    if not 1 <= port <= 65535 or timeout <= 0:
        raise ConfigError("PORT must be 1-65535 and REQUEST_TIMEOUT_S positive")
    return Settings(
        service_name=env["SERVICE_NAME"],
        port=port,
        tickets_url=_url(env, "TICKETS_URL"),
        triage_url=_url(env, "TRIAGE_URL"),
        redis_url=_url(env, "REDIS_URL", ("redis", "rediss")),
        request_timeout_s=timeout,
        feature_auto_triage=_bool(env.get("FEATURE_AUTO_TRIAGE", ""), "FEATURE_AUTO_TRIAGE"),
        api_token=env.get("API_TOKEN", ""),
    )
