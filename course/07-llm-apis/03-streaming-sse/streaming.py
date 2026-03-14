"""Server-sent events: a tiny parser plus sync and async streaming with the SDK."""

from __future__ import annotations

import json
import time
from collections.abc import AsyncIterator, Iterable, Iterator
from dataclasses import dataclass
from typing import Any

from openai import AsyncOpenAI, OpenAI


def parse_sse(lines: Iterable[str]) -> Iterator[dict[str, Any]]:
    """Yield JSON payloads from SSE lines until the ``[DONE]`` sentinel."""
    data: list[str] = []
    for raw in lines:
        line = raw.rstrip("\r\n")
        if line.startswith(":"):
            continue  # comment / keep-alive
        if line.startswith("data:"):
            data.append(line[5:].lstrip())
            continue
        if line == "" and data:
            payload = "\n".join(data)
            data = []
            if payload == "[DONE]":
                return
            yield json.loads(payload)


@dataclass
class StreamResult:
    text: str
    pieces: int
    ttft_s: float
    total_s: float


def stream_answer(client: OpenAI, prompt: str, model: str = "demo-model") -> StreamResult:
    start = time.perf_counter()
    first: float | None = None
    parts: list[str] = []
    stream = client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": prompt}], stream=True
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            first = first if first is not None else time.perf_counter() - start
            parts.append(delta)
    total = time.perf_counter() - start
    return StreamResult("".join(parts), len(parts), first if first is not None else total, total)


async def astream_answer(
    client: AsyncOpenAI, prompt: str, model: str = "demo-model"
) -> AsyncIterator[str]:
    stream = await client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": prompt}], stream=True
    )
    async for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
