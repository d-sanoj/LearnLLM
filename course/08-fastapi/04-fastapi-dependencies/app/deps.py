from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Header, HTTPException


@dataclass(frozen=True)
class Settings:
    api_key: str = "change-me"
    service_name: str = "tickets"


@lru_cache
def get_settings() -> Settings:
    return Settings()


@dataclass
class Repository:
    items: dict[int, str] = field(default_factory=dict)
    closed: bool = False


CLEANUP_LOG: list[str] = []


def get_repository() -> Iterator[Repository]:
    repo = Repository({1: "Printer jammed"})
    try:
        yield repo
    finally:
        repo.closed = True
        CLEANUP_LOG.append("repository closed")


class TicketService:
    def __init__(self, repo: Repository) -> None:
        self.repo = repo

    def title(self, ticket_id: int) -> str | None:
        return self.repo.items.get(ticket_id)


SettingsDep = Annotated[Settings, Depends(get_settings)]
RepoDep = Annotated[Repository, Depends(get_repository)]


def get_service(repo: RepoDep) -> TicketService:
    return TicketService(repo)


def require_api_key(
    settings: SettingsDep, x_api_key: Annotated[str | None, Header()] = None
) -> None:
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="invalid API key")


ServiceDep = Annotated[TicketService, Depends(get_service)]
