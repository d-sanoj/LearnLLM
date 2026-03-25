from __future__ import annotations

from dataclasses import asdict
from typing import Annotated, Any

from fastapi import APIRouter, FastAPI, Header, HTTPException, Query, Response
from pydantic import BaseModel, Field

from .idempotency import IdempotencyConflict, IdempotencyStore
from .pagination import decode_cursor, encode_cursor
from .service import TriageService


class TicketIn(BaseModel):
    title: str = Field(min_length=3, max_length=120)


class TicketOut(BaseModel):
    id: int
    title: str
    category: str
    status: str


class TicketPage(BaseModel):
    items: list[TicketOut]
    next_cursor: str | None


def create_app() -> FastAPI:
    service, store = TriageService(), IdempotencyStore()
    v1 = APIRouter(prefix="/v1")

    @v1.post("/tickets", status_code=201, response_model=TicketOut)
    def create_ticket(
        payload: TicketIn,
        response: Response,
        idempotency_key: Annotated[str | None, Header()] = None,
    ) -> dict[str, Any]:
        body = payload.model_dump()
        if idempotency_key:
            try:
                stored = store.lookup(idempotency_key, body)
            except IdempotencyConflict as exc:
                raise HTTPException(422, "Idempotency-Key reused with a different body") from exc
            if stored:
                response.status_code = stored.status
                response.headers["Idempotent-Replayed"] = "true"
                return stored.body
        result = asdict(service.create(payload.title))
        if idempotency_key:
            store.save(idempotency_key, body, 201, result)
        return result

    @v1.get("/tickets", response_model=TicketPage)
    def list_tickets(
        cursor: str | None = None, limit: int = Query(default=20, ge=1, le=100)
    ) -> dict[str, Any]:
        try:
            after = decode_cursor(cursor)
        except ValueError as exc:
            raise HTTPException(400, "invalid cursor") from exc
        items = service.page(after, limit + 1)
        has_more = len(items) > limit
        items = items[:limit]
        return {
            "items": [asdict(t) for t in items],
            "next_cursor": encode_cursor(items[-1].id) if has_more else None,
        }

    app = FastAPI(title="Ticket Triage API", version="1.0.0")
    app.include_router(v1)
    return app
