"""Thin API gateway: routing, auth pass-through, aggregation and failure mapping."""

from __future__ import annotations

import os
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException, Request, Response

from gateway.routes import forwarded, resolve


def create_app(
    services: dict[str, str],
    transport: httpx.AsyncBaseTransport | None = None,
    timeout: float = 5.0,
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        async with httpx.AsyncClient(transport=transport, timeout=timeout) as client:
            app.state.http = client
            yield

    app = FastAPI(title="gateway", lifespan=lifespan)

    def headers_for(request: Request) -> dict[str, str]:
        if not request.headers.get("authorization", "").lower().startswith("bearer "):
            raise HTTPException(401, "missing bearer token", headers={"WWW-Authenticate": "Bearer"})
        h = forwarded(dict(request.headers))
        h.setdefault("x-request-id", request.headers.get("x-request-id") or uuid.uuid4().hex)
        return h

    async def call(
        request: Request, method: str, url: str, headers: dict[str, str], json: object = None
    ) -> httpx.Response:
        client: httpx.AsyncClient = request.app.state.http
        try:
            return await client.request(method, url, headers=headers, json=json)
        except httpx.TimeoutException as exc:
            raise HTTPException(504, f"upstream timeout: {url}") from exc
        except httpx.TransportError as exc:
            raise HTTPException(502, f"upstream unavailable: {url}") from exc

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/tickets/{ticket_id}/triage")
    async def triage_ticket(ticket_id: int, request: Request) -> dict[str, object]:
        h = headers_for(request)
        tickets, triage = services["tickets"].rstrip("/"), services["triage"].rstrip("/")
        t = await call(request, "GET", f"{tickets}/tickets/{ticket_id}", h)
        if t.status_code != 200:
            raise HTTPException(t.status_code, t.json().get("detail", "ticket lookup failed"))
        ticket = t.json()
        r = await call(
            request,
            "POST",
            f"{triage}/triage",
            h,
            {"subject": ticket["subject"], "body": ticket["body"]},
        )
        if r.status_code != 200:
            raise HTTPException(502, "triage failed")
        patch = {**r.json(), "status": "triaged"}
        u = await call(request, "PATCH", f"{tickets}/tickets/{ticket_id}", h, patch)
        result: dict[str, object] = u.json()
        return result

    @app.api_route("/api/{path:path}", methods=["GET", "POST", "PATCH", "DELETE"])
    async def proxy(path: str, request: Request) -> Response:
        h = headers_for(request)
        try:
            base, sub = resolve(path, services)
        except LookupError as exc:
            raise HTTPException(404, f"no route for /api/{path}") from exc
        url = f"{base}{sub}" + (f"?{request.url.query}" if request.url.query else "")
        client: httpx.AsyncClient = request.app.state.http
        try:
            up = await client.request(request.method, url, headers=h, content=await request.body())
        except httpx.TimeoutException as exc:
            raise HTTPException(504, f"upstream timeout: {url}") from exc
        except httpx.TransportError as exc:
            raise HTTPException(502, f"upstream unavailable: {url}") from exc
        keep = {
            k: v for k, v in up.headers.items() if k.lower() in ("content-type", "x-request-id")
        }
        return Response(up.content, status_code=up.status_code, headers=keep)

    return app


def app_from_env() -> FastAPI:
    return create_app({"tickets": os.environ["TICKETS_URL"], "triage": os.environ["TRIAGE_URL"]})
