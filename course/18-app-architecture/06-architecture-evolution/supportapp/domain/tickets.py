"""Pure domain model: no framework or infrastructure imports."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class Ticket:
    id: int
    subject: str
    status: str = "open"

    def resolve(self) -> None:
        if self.status == "resolved":
            raise ValueError("already resolved")
        self.status = "resolved"


class TicketRepository(Protocol):
    def get(self, ticket_id: int) -> Ticket: ...
    def save(self, ticket: Ticket) -> None: ...
