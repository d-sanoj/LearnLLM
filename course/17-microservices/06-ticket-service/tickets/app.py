"""HTTP layer of the tickets service."""

from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException

from tickets.repo import (
    MemoryRepo,
    SqliteRepo,
    Status,
    Ticket,
    TicketIn,
    TicketPatch,
    TicketRepo,
    can_transition,
)


def create_app(repo: TicketRepo) -> FastAPI:
    app = FastAPI(title="tickets", version="1.0.0")

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/tickets", status_code=201, operation_id="createTicket")
    def create(data: TicketIn) -> Ticket:
        return repo.add(data)

    @app.get("/tickets", operation_id="listTickets")
    def list_tickets(status: Status | None = None) -> list[Ticket]:
        return repo.list(status)

    @app.get(
        "/tickets/{ticket_id}",
        operation_id="getTicket",
        responses={404: {"description": "Not found"}},
    )
    def get(ticket_id: int) -> Ticket:
        ticket = repo.get(ticket_id)
        if ticket is None:
            raise HTTPException(404, "ticket not found")
        return ticket

    @app.patch(
        "/tickets/{ticket_id}",
        operation_id="updateTicket",
        responses={404: {"description": "Not found"}, 409: {"description": "Invalid transition"}},
    )
    def update(ticket_id: int, patch: TicketPatch) -> Ticket:
        ticket = get(ticket_id)
        changes = patch.model_dump(exclude_unset=True)
        if "status" in changes and not can_transition(ticket.status, changes["status"]):
            raise HTTPException(409, f"cannot move from {ticket.status} to {changes['status']}")
        updated = ticket.model_copy(update=changes)
        repo.save(updated)
        return updated

    return app


def app_from_env() -> FastAPI:
    path = os.environ.get("TICKETS_DB")
    return create_app(SqliteRepo(path) if path else MemoryRepo())
