from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse

app = FastAPI()


async def fake_tokens(prompt: str, delay: float = 0.0) -> AsyncIterator[str]:
    if "FAIL" in prompt:
        yield "Partial "
        raise RuntimeError("provider stream broke")
    for word in f"You asked about {prompt}. Try restarting first.".split():
        await asyncio.sleep(delay)
        yield word + " "


def sse(event: str | None, data: object) -> str:
    head = f"event: {event}\n" if event else ""
    return f"{head}data: {json.dumps(data)}\n\n"


@app.get("/v1/stream/raw")
async def stream_raw(q: str) -> StreamingResponse:
    return StreamingResponse(fake_tokens(q), media_type="text/plain")


@app.get("/v1/stream/sse")
async def stream_sse(q: str, request: Request) -> StreamingResponse:
    async def events() -> AsyncIterator[str]:
        try:
            async for token in fake_tokens(q):
                if await request.is_disconnected():
                    return  # stop generating (and paying) for a closed connection
                yield sse(None, {"token": token})
            yield sse("done", {})
        except RuntimeError:
            yield sse("error", {"message": "generation failed"})

    headers = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    return StreamingResponse(events(), media_type="text/event-stream", headers=headers)
