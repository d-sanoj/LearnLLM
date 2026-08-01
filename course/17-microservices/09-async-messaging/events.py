"""Versioned domain events with JSON serialisation."""

from __future__ import annotations

import datetime as dt
import json
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, ClassVar


def _now() -> str:
    return dt.datetime.now(dt.UTC).isoformat()


@dataclass(frozen=True)
class Event:
    type: ClassVar[str] = "Event"
    version: ClassVar[int] = 1
    id: str = field(default_factory=lambda: uuid.uuid4().hex, kw_only=True)
    occurred_at: str = field(default_factory=_now, kw_only=True)

    def to_message(self) -> dict[str, str]:
        return {"type": self.type, "version": str(self.version), "data": json.dumps(asdict(self))}


@dataclass(frozen=True)
class TicketOpened(Event):
    type: ClassVar[str] = "TicketOpened"
    ticket_id: int
    subject: str
    body: str


@dataclass(frozen=True)
class TicketTriaged(Event):
    type: ClassVar[str] = "TicketTriaged"
    ticket_id: int
    category: str
    priority: str


REGISTRY: dict[str, type[Event]] = {cls.type: cls for cls in (TicketOpened, TicketTriaged)}


def from_message(msg: dict[str, str]) -> Event:
    cls = REGISTRY[msg["type"]]
    data: dict[str, Any] = json.loads(msg["data"])
    known = {f for f in cls.__dataclass_fields__}
    return cls(**{k: v for k, v in data.items() if k in known})  # ignore unknown (newer) fields
