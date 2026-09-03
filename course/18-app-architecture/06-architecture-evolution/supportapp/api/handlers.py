"""Delivery layer: translates requests to service calls (framework-free here for brevity)."""

from __future__ import annotations

from supportapp.domain.tickets import TicketRepository
from supportapp.service.resolve import resolve_ticket


def post_resolve(repo: TicketRepository, ticket_id: int) -> dict[str, object]:
    ticket = resolve_ticket(repo, ticket_id)
    return {"id": ticket.id, "status": ticket.status}
