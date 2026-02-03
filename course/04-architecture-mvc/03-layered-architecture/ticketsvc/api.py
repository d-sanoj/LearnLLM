from __future__ import annotations

from typing import Any

from .models import Ticket
from .service import TicketNotFound, TicketService


def _view(ticket: Ticket) -> dict[str, Any]:
    return {"id": ticket.id, "title": ticket.title, "status": ticket.status}


def post_ticket(service: TicketService, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    try:
        return 201, _view(service.open_ticket(str(payload.get("title", ""))))
    except ValueError as exc:
        return 422, {"error": str(exc)}


def close_ticket(service: TicketService, ticket_id: int) -> tuple[int, dict[str, Any]]:
    try:
        return 200, _view(service.close_ticket(ticket_id))
    except TicketNotFound:
        return 404, {"error": "not found"}
    except ValueError as exc:
        return 409, {"error": str(exc)}


def get_tickets(service: TicketService) -> tuple[int, list[dict[str, Any]]]:
    return 200, [_view(t) for t in service.list_tickets()]
