"""A first FastAPI application: routes, path and query parameters, 404s."""

from __future__ import annotations

from typing import Literal

from fastapi import FastAPI, HTTPException, Query

app = FastAPI(title="Ticket API", version="0.1.0")

TICKETS = [
    {"id": 1, "title": "Printer jammed", "status": "open"},
    {"id": 2, "title": "VPN down", "status": "closed"},
    {"id": 3, "title": "New laptop request", "status": "open"},
]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/tickets")
def list_tickets(
    status: Literal["open", "closed"] | None = None,
    limit: int = Query(default=10, ge=1, le=100),
) -> list[dict[str, object]]:
    items = [t for t in TICKETS if status is None or t["status"] == status]
    return items[:limit]


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int) -> dict[str, object]:
    for ticket in TICKETS:
        if ticket["id"] == ticket_id:
            return ticket
    raise HTTPException(status_code=404, detail=f"ticket {ticket_id} not found")
