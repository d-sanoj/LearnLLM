from __future__ import annotations

import json
import os
from dataclasses import replace
from pathlib import Path
from typing import Protocol

from .models import Ticket


class TicketRepository(Protocol):
    def add(self, ticket: Ticket) -> None: ...
    def get(self, ticket_id: int) -> Ticket | None: ...
    def list(self) -> list[Ticket]: ...
    def snapshot(self) -> dict[int, Ticket]: ...
    def restore(self, state: dict[int, Ticket]) -> None: ...


class InMemoryRepository:
    def __init__(self) -> None:
        self._items: dict[int, Ticket] = {}

    def add(self, ticket: Ticket) -> None:
        self._items[ticket.id] = replace(ticket)

    def get(self, ticket_id: int) -> Ticket | None:
        item = self._items.get(ticket_id)
        return replace(item) if item else None

    def list(self) -> list[Ticket]:
        return [replace(t) for _, t in sorted(self._items.items())]

    def snapshot(self) -> dict[int, Ticket]:
        return {i: replace(t) for i, t in self._items.items()}

    def restore(self, state: dict[int, Ticket]) -> None:
        self._items = state


class JsonFileRepository(InMemoryRepository):
    """Same behaviour, persisted atomically to a JSON file after every change."""

    def __init__(self, path: Path) -> None:
        super().__init__()
        self.path = path
        if path.exists():
            for raw in json.loads(path.read_text()):
                self._items[raw["id"]] = Ticket(**raw)

    def _flush(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps([t.to_dict() for t in self.list()]))
        os.replace(tmp, self.path)

    def add(self, ticket: Ticket) -> None:
        super().add(ticket)
        self._flush()

    def restore(self, state: dict[int, Ticket]) -> None:
        super().restore(state)
        self._flush()
