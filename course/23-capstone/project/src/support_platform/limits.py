"""Per-tenant token-bucket rate limiting and a semantic answer cache."""

from __future__ import annotations

import contextlib
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

from support_platform.retrieval import Embedder


@dataclass
class TokenBucket:
    rate_per_minute: float
    burst: int = 10
    clock: Callable[[], float] = time.monotonic
    _state: dict[str, tuple[float, float]] = field(default_factory=dict)

    def allow(self, key: str) -> tuple[bool, float]:
        now = self.clock()
        tokens, last = self._state.get(key, (float(self.burst), now))
        tokens = min(self.burst, tokens + (now - last) * self.rate_per_minute / 60)
        if tokens >= 1:
            self._state[key] = (tokens - 1, now)
            return True, 0.0
        self._state[key] = (tokens, now)
        return False, (1 - tokens) * 60 / self.rate_per_minute


@dataclass
class SemanticCache:
    embedder: Embedder
    threshold: float = 0.95
    ttl: float = 3600
    clock: Callable[[], float] = time.monotonic
    _entries: dict[str, list[tuple[np.ndarray, Any, float]]] = field(default_factory=dict)
    hits: int = 0

    def get(self, tenant: str, question: str) -> Any | None:
        q = self.embedder.embed([question])[0]
        now = self.clock()
        live = [(v, r, t) for v, r, t in self._entries.get(tenant, []) if now - t < self.ttl]
        self._entries[tenant] = live
        best = max(live, key=lambda e: float(e[0] @ q), default=None)
        if best is not None and float(best[0] @ q) >= self.threshold:
            self.hits += 1
            return best[1]
        return None

    def put(self, tenant: str, question: str, response: Any) -> None:
        self._entries.setdefault(tenant, []).append(
            (self.embedder.embed([question])[0], response, self.clock())
        )


def install(
    app: FastAPI, limiter: TokenBucket, prefixes: tuple[str, ...] = ("/ask", "/agent")
) -> None:
    @app.middleware("http")
    async def rate_limit(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        if request.url.path.startswith(prefixes):
            key = request.client.host if request.client else "unknown"
            header = request.headers.get("authorization", "")
            if header.lower().startswith("bearer "):
                with contextlib.suppress(
                    PermissionError
                ):  # the route's auth dependency rejects bad tokens
                    key = "tenant:" + request.app.state.verifier.verify(header[7:]).tenant
            allowed, retry_after = limiter.allow(key)
            if not allowed:
                return JSONResponse(
                    {"detail": "rate limit exceeded"},
                    status_code=429,
                    headers={"Retry-After": str(max(1, round(retry_after)))},
                )
        return await call_next(request)
