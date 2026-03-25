from __future__ import annotations

import datetime as dt
from typing import Any

from fastapi import FastAPI, HTTPException, Response, status

from .schemas import TicketCreate, TicketRead, TicketUpdate

app = FastAPI(title="Ticket API")
DB: dict[int, dict[str, Any]] = {}


@app.post("/tickets", status_code=status.HTTP_201_CREATED, response_model=TicketRead)
def create_ticket(payload: TicketCreate, response: Response) -> dict[str, Any]:
    ticket_id = max(DB, default=0) + 1
    DB[ticket_id] = {
        **payload.model_dump(),
        "id": ticket_id,
        "status": "open",
        "created_at": dt.datetime.now(dt.UTC),
        "internal_notes": "never expose this",
    }
    response.headers["Location"] = f"/tickets/{ticket_id}"
    return DB[ticket_id]  # response_model filters out internal_notes


@app.get("/tickets/{ticket_id}", response_model=TicketRead)
def read_ticket(ticket_id: int) -> dict[str, Any]:
    if ticket_id not in DB:
        raise HTTPException(404, "ticket not found")
    return DB[ticket_id]


@app.patch("/tickets/{ticket_id}", response_model=TicketRead)
def update_ticket(ticket_id: int, payload: TicketUpdate) -> dict[str, Any]:
    if ticket_id not in DB:
        raise HTTPException(404, "ticket not found")
    DB[ticket_id].update(payload.model_dump(exclude_unset=True))
    return DB[ticket_id]
