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


class TicketRepo(Protocol):
    def add(self, data: TicketIn) -> Ticket: ...
    def get(self, ticket_id: int) -> Ticket | None: ...
    def list(self, status: str | None = None) -> list[Ticket]: ...
    def save(self, ticket: Ticket) -> None: ...


class MemoryRepo:
    def __init__(self) -> None:
        self.rows: dict[int, Ticket] = {}

    def add(self, data: TicketIn) -> Ticket:
        t = Ticket(id=len(self.rows) + 1, **data.model_dump())
        self.rows[t.id] = t
        return t

    def get(self, ticket_id: int) -> Ticket | None:
        return self.rows.get(ticket_id)

    def list(self, status: str | None = None) -> list[Ticket]:
        return [t for t in self.rows.values() if status is None or t.status == status]

    def save(self, ticket: Ticket) -> None:
        self.rows[ticket.id] = ticket


class SqliteRepo:
    COLS = ("id", "customer", "subject", "body", "status", "category", "priority", "summary")

    def __init__(self, path: str = ":memory:") -> None:
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS tickets (id INTEGER PRIMARY KEY AUTOINCREMENT, customer TEXT, subject TEXT,"
            " body TEXT, status TEXT, category TEXT, priority TEXT, summary TEXT)"
        )

    def _row(self, row: tuple[object, ...]) -> Ticket:
        return Ticket.model_validate(dict(zip(self.COLS, row, strict=True)))

    def add(self, data: TicketIn) -> Ticket:
        with self.db:
            cur = self.db.execute(
                "INSERT INTO tickets (customer, subject, body, status) VALUES (?, ?, ?, 'open')",
                (data.customer, data.subject, data.body),
            )
        ticket = self.get(int(cur.lastrowid or 0))
        assert ticket is not None
        return ticket

    def get(self, ticket_id: int) -> Ticket | None:
        row = self.db.execute(
            f"SELECT {', '.join(self.COLS)} FROM tickets WHERE id = ?", (ticket_id,)
        ).fetchone()
        return self._row(row) if row else None

    def list(self, status: str | None = None) -> list[Ticket]:
        sql = f"SELECT {', '.join(self.COLS)} FROM tickets"
        rows = (
            self.db.execute(sql + " WHERE status = ?", (status,))
            if status
            else self.db.execute(sql)
        )
        return [self._row(r) for r in rows.fetchall()]

    def save(self, ticket: Ticket) -> None:
        with self.db:
            self.db.execute(
                "UPDATE tickets SET status=?, category=?, priority=?, summary=? WHERE id=?",
                (ticket.status, ticket.category, ticket.priority, ticket.summary, ticket.id),
            )
