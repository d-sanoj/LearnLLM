"""Application service: orchestrates domain objects through ports."""

from __future__ import annotations

from supportapp.domain.tickets import Ticket, TicketRepository


def resolve_ticket(repo: TicketRepository, ticket_id: int) -> Ticket:
    ticket = repo.get(ticket_id)
    ticket.resolve()
    repo.save(ticket)
    return ticket
