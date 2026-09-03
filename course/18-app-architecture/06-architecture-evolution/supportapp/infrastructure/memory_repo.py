"""Adapter implementing the domain's repository port."""

from __future__ import annotations

from supportapp.domain.tickets import Ticket


class MemoryTicketRepository:
    def __init__(self, tickets: list[Ticket]) -> None:
        self.rows = {t.id: t for t in tickets}

    def get(self, ticket_id: int) -> Ticket:
        return self.rows[ticket_id]

    def save(self, ticket: Ticket) -> None:
        self.rows[ticket.id] = ticket
