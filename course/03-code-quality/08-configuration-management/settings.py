"""Typed application settings loaded from the environment."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env", extra="ignore")

    environment: Literal["development", "test", "production"] = "development"
    debug: bool = False
    database_url: str = "sqlite:///./dev.db"
    api_key: SecretStr = SecretStr("")
    request_timeout: float = Field(default=10.0, gt=0, le=120)

    @model_validator(mode="after")
    def production_rules(self) -> Settings:
        if self.environment == "production":
            if self.debug:
                raise ValueError("debug must be off in production")
            if not self.api_key.get_secret_value():
                raise ValueError("api_key is required in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
