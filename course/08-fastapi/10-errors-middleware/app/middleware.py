from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from .errors import TicketClosed, TicketNotFound, register_error_handlers

ALLOWED_ORIGINS = ["https://helpdesk.example.com"]


def create_app() -> FastAPI:
    app = FastAPI()
    register_error_handlers(app)

    @app.middleware("http")
    async def request_id(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        rid = request.headers.get("x-request-id") or uuid.uuid4().hex
        request.state.request_id = rid
        response = await call_next(request)
        response.headers["X-Request-ID"] = rid
        return response

    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-Request-ID"],
    )

    @app.get("/tickets/{ticket_id}")
    def get_ticket(ticket_id: int) -> dict[str, object]:
        if ticket_id == 42:
            raise TicketClosed(f"Ticket {ticket_id} is closed")
        if ticket_id != 1:
            raise TicketNotFound(f"No ticket with id {ticket_id}")
        return {"id": 1, "title": "Printer jammed"}

    @app.get("/boom")
    def boom() -> None:
        raise RuntimeError("secret internal detail")

    return app
