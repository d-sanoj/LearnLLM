"""Transactional outbox on SQLite with a relay that publishes at least once."""

from __future__ import annotations

import json
import sqlite3
import uuid
from collections.abc import Callable


class TicketStore:
    def __init__(self) -> None:
        self.db = sqlite3.connect(":memory:")
        self.db.executescript(
            "CREATE TABLE tickets (id INTEGER PRIMARY KEY, subject TEXT NOT NULL);"
            "CREATE TABLE outbox (id TEXT PRIMARY KEY, type TEXT, payload TEXT, sent INTEGER DEFAULT 0);"
        )

    def open_ticket(self, subject: str, fail_after_insert: bool = False) -> int:
        with self.db:  # one local transaction: both rows or neither
            cur = self.db.execute("INSERT INTO tickets (subject) VALUES (?)", (subject,))
            ticket_id = int(cur.lastrowid or 0)
            if fail_after_insert:
                raise RuntimeError("crash before commit")
            self.db.execute(
                "INSERT INTO outbox (id, type, payload) VALUES (?, 'TicketOpened', ?)",
                (uuid.uuid4().hex, json.dumps({"ticket_id": ticket_id, "subject": subject})),
            )
        return ticket_id

    def counts(self) -> tuple[int, int]:
        t = self.db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
        o = self.db.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
        return int(t), int(o)


def relay(
    store: TicketStore,
    publish: Callable[[str, str, dict[str, object]], None],
    crash_before_mark: bool = False,
) -> int:
    rows = store.db.execute(
        "SELECT id, type, payload FROM outbox WHERE sent = 0 ORDER BY rowid"
    ).fetchall()
    for event_id, etype, payload in rows:
        publish(event_id, etype, json.loads(payload))
        if crash_before_mark:
            raise RuntimeError("relay crashed after publishing")
        with store.db:
            store.db.execute("UPDATE outbox SET sent = 1 WHERE id = ?", (event_id,))
    return len(rows)


class DedupingConsumer:
    def __init__(self) -> None:
        self.seen: set[str] = set()
        self.handled: list[dict[str, object]] = []

    def __call__(self, event_id: str, etype: str, payload: dict[str, object]) -> None:
        if event_id in self.seen:
            return
        self.seen.add(event_id)
        self.handled.append(payload)
