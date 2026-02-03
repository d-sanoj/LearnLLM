from __future__ import annotations

from .models import Ticket


class InMemoryTicketRepository:
    def __init__(self) -> None:
        self._items: dict[int, Ticket] = {}

    def next_id(self) -> int:
        return max(self._items, default=0) + 1

    def save(self, ticket: Ticket) -> None:
        self._items[ticket.id] = ticket

    def get(self, ticket_id: int) -> Ticket | None:
        return self._items.get(ticket_id)

    def list(self) -> list[Ticket]:
        return sorted(self._items.values(), key=lambda t: t.id)
