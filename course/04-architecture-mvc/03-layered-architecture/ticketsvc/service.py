from __future__ import annotations

from .models import Ticket
from .repository import InMemoryTicketRepository


class TicketNotFound(Exception):
    pass


class TicketService:
    def __init__(self, repository: InMemoryTicketRepository) -> None:
        self.repository = repository

    def open_ticket(self, title: str) -> Ticket:
        if not title.strip():
            raise ValueError("title must not be empty")
        ticket = Ticket(self.repository.next_id(), title.strip())
        self.repository.save(ticket)
        return ticket

    def close_ticket(self, ticket_id: int) -> Ticket:
        ticket = self.repository.get(ticket_id)
        if ticket is None:
            raise TicketNotFound(ticket_id)
        if ticket.status != "open":
            raise ValueError("only open tickets can be closed")
        ticket.status = "closed"
        self.repository.save(ticket)
        return ticket

    def list_tickets(self) -> list[Ticket]:
        return self.repository.list()
