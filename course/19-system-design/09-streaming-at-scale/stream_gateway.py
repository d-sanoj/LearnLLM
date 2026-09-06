"""SSE token relay with bounded buffers, timeouts, per-tenant limits, cancellation, and a load generator."""

from __future__ import annotations

import asyncio
import json
import time
from collections import Counter
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse

TokenSource = Callable[[str], AsyncIterator[str]]


async def fake_llm(prompt: str, delay: float = 0.005, n: int = 20) -> AsyncIterator[str]:
    for i in range(n):
        await asyncio.sleep(delay)
        yield f"tok{i} "


def sse(event: str, data: Any) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


def create_app(
    source: TokenSource = fake_llm,
    max_per_tenant: int = 2,
    idle_timeout: float = 1.0,
    deadline: float = 30.0,
    buffer: int = 8,
) -> FastAPI:
    app = FastAPI(title="stream-gateway")
    active: Counter[str] = Counter()
    app.state.cancelled = 0

    @app.get("/stream")
    async def stream(prompt: str, request: Request) -> StreamingResponse:
        tenant = request.headers.get("x-tenant", "anonymous")
        if active[tenant] >= max_per_tenant:
            raise HTTPException(429, "too many concurrent streams", headers={"Retry-After": "1"})
        active[tenant] += 1
        queue: asyncio.Queue[str | None] = asyncio.Queue(maxsize=buffer)

        async def produce() -> None:
            try:
                async for tok in source(prompt):
                    await queue.put(tok)  # blocks when the client is slow: backpressure
                await queue.put(None)
            except asyncio.CancelledError:
                app.state.cancelled += 1
                raise

        async def events() -> AsyncIterator[str]:
            producer = asyncio.create_task(produce())
            start = time.monotonic()
            n = 0
            try:
                while True:
                    remaining = deadline - (time.monotonic() - start)
                    try:
                        tok = await asyncio.wait_for(
                            queue.get(), timeout=min(idle_timeout, max(remaining, 0.001))
                        )
                    except TimeoutError:
                        reason = "deadline" if remaining <= idle_timeout else "idle timeout"
                        yield sse("error", {"reason": reason})
                        return
                    if tok is None:
                        yield sse("done", {"tokens": n})
                        return
                    n += 1
                    yield sse("token", {"i": n, "text": tok})
            finally:
                producer.cancel()
                await asyncio.gather(producer, return_exceptions=True)
                active[tenant] -= 1

        return StreamingResponse(
            events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"}
        )

    return app


def parse_events(text: str) -> list[tuple[str, Any]]:
    out = []
    for block in text.strip().split("\n\n"):
        lines = dict(line.split(": ", 1) for line in block.splitlines() if ": " in line)
        out.append((lines["event"], json.loads(lines["data"])))
    return out


@dataclass
class StreamResult:
    status: int = 0
    body: str = ""
    ttft: float | None = None
    total: float = 0.0

    @property
    def events(self) -> list[tuple[str, Any]]:
        return parse_events(self.body) if self.body.strip() else []


async def asgi_get(
    app: FastAPI,
    path: str,
    query: dict[str, str],
    headers: dict[str, str] | None = None,
    disconnect_after_tokens: int | None = None,
) -> StreamResult:
    """Drive the ASGI app directly so chunks arrive as they are sent.

    httpx's ASGITransport collects the whole body before returning, which hides streaming
    behaviour; this tiny driver also lets a test simulate the client disconnecting.
    """
    res = StreamResult()
    disconnect = asyncio.Event()
    asked = False
    start = time.perf_counter()

    async def receive() -> dict[str, Any]:
        nonlocal asked
        if not asked:
            asked = True
            return {"type": "http.request", "body": b"", "more_body": False}
        await disconnect.wait()
        return {"type": "http.disconnect"}

    async def send(msg: dict[str, Any]) -> None:
        if msg["type"] == "http.response.start":
            res.status = msg["status"]
        elif msg["type"] == "http.response.body" and msg.get("body"):
            res.body += msg["body"].decode()
            if res.ttft is None and "event: token" in res.body:
                res.ttft = time.perf_counter() - start
            if (
                disconnect_after_tokens
                and res.body.count("event: token") >= disconnect_after_tokens
            ):
                disconnect.set()

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": urlencode(query).encode(),
        "headers": [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()],
        "client": ("127.0.0.1", 1234),
        "server": ("test", 80),
    }
    await app(scope, receive, send)  # type: ignore[arg-type]
    res.total = time.perf_counter() - start
    return res


async def load_test(app: FastAPI, streams: int, tenants: int) -> dict[str, float]:
    results = await asyncio.gather(
        *(
            asgi_get(app, "/stream", {"prompt": "hi"}, {"x-tenant": f"t{i % tenants}"})
            for i in range(streams)
        )
    )
    ok = [r for r in results if r.status == 200]
    return {
        "streams": float(len(ok)),
        "max_ttft_s": max(r.ttft or 0.0 for r in ok),
        "max_total_s": max(r.total for r in ok),
    }
