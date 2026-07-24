"""Domain types, transition rules and two repository implementations."""

from __future__ import annotations

import sqlite3
from typing import Literal, Protocol

from pydantic import BaseModel, Field

Status = Literal["open", "triaged", "resolved"]
TRANSITIONS: dict[str, set[str]] = {
    "open": {"triaged", "resolved"},
    "triaged": {"resolved"},
    "resolved": {"open"},
}


class TicketIn(BaseModel):
    customer: str = Field(min_length=1)
    subject: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1)


class TicketPatch(BaseModel):
    status: Status | None = None
    category: str | None = None
    priority: str | None = None
    summary: str | None = None


class Ticket(TicketIn):
    id: int
    status: Status = "open"
    category: str | None = None
    priority: str | None = None
    summary: str | None = None


def can_transition(old: str, new: str) -> bool:
    return old == new or new in TRANSITIONS.get(old, set())
