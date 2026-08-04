"""Idempotent consumers and HTTP idempotency keys."""

from __future__ import annotations

import hashlib
import json
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Annotated, Any

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field


class IdempotentConsumer:
    def __init__(self, handler: Callable[[dict[str, Any]], None], max_ids: int = 10_000) -> None:
        self.handler, self.max_ids = handler, max_ids
        self.seen: OrderedDict[str, None] = OrderedDict()

    def handle(self, msg_id: str, payload: dict[str, Any]) -> bool:
        if msg_id in self.seen:
            return False
        self.handler(payload)
        self.seen[msg_id] = None
        if len(self.seen) > self.max_ids:
            self.seen.popitem(last=False)
        return True


@dataclass
class Record:
    fingerprint: str
    created: float
    status: int | None = None
    body: Any = None


@dataclass
class IdempotencyStore:
    ttl: float = 24 * 3600
    clock: Callable[[], float] = time.time
    records: dict[str, Record] = field(default_factory=dict)

    def begin(self, key: str, fingerprint: str) -> Record | None:
        """Return a stored record to replay, or None if the caller should execute."""
        rec = self.records.get(key)
        if rec and self.clock() - rec.created > self.ttl:
            rec = None
        if rec is None:
            self.records[key] = Record(fingerprint, self.clock())
            return None
        if rec.fingerprint != fingerprint:
            raise HTTPException(422, "Idempotency-Key reused with a different request")
        if rec.status is None:
            raise HTTPException(409, "request with this Idempotency-Key is still in progress")
        return rec

    def finish(self, key: str, status: int, body: Any) -> None:
        self.records[key].status, self.records[key].body = status, body


def fingerprint(payload: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


class RefundIn(BaseModel):
    ticket_id: int
    amount_cents: int = Field(gt=0)


def create_app(store: IdempotencyStore | None = None) -> FastAPI:
    app = FastAPI(title="refunds")
    app.state.store = store or IdempotencyStore()
    app.state.refunds = []

    @app.post("/refunds", status_code=201)
    def refund(
        data: RefundIn, idempotency_key: Annotated[str, Header(min_length=8)]
    ) -> JSONResponse:
        st: IdempotencyStore = app.state.store
        replay = st.begin(idempotency_key, fingerprint(data.model_dump()))
        if replay is not None:
            return JSONResponse(replay.body, status_code=replay.status or 201)
        refund = {"id": len(app.state.refunds) + 1, **data.model_dump()}
        app.state.refunds.append(refund)
        st.finish(idempotency_key, 201, refund)
        return JSONResponse(refund, status_code=201)

    return app
