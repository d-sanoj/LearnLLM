"""Typed settings loaded from SP_* environment variables."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SP_", env_file=".env", extra="ignore")

    env: str = "dev"
    database_url: str = "sqlite+pysqlite:///:memory:"
    oidc_issuer: str = "http://localhost:9000"
    oidc_audience: str = "support-platform"
    refusal_threshold: float = 0.2
    daily_budget_usd: float = 5.0
    rate_limit_per_minute: int = 60
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
