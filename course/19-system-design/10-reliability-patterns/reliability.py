"""Deadlines, bulkheads, provider fallback chains and graceful degradation."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field


class DeadlineExceeded(TimeoutError):
    pass


class BulkheadFull(RuntimeError):
    pass


@dataclass
class Deadline:
    seconds: float
    start: float = field(default_factory=time.monotonic)

    @property
    def remaining(self) -> float:
        return max(0.0, self.seconds - (time.monotonic() - self.start))

    def budget(self, share: float, cap: float | None = None) -> float:
        b = self.remaining * share
        return min(b, cap) if cap is not None else b


class Bulkhead:
    def __init__(self, limit: int, max_wait: float = 0.05) -> None:
        self.sem = asyncio.Semaphore(limit)
        self.max_wait = max_wait

    async def run(self, fn: Callable[[], Awaitable[str]]) -> str:
        try:
            await asyncio.wait_for(self.sem.acquire(), timeout=self.max_wait)
        except TimeoutError as exc:
            raise BulkheadFull("dependency saturated") from exc
        try:
            return await fn()
        finally:
            self.sem.release()


Provider = Callable[[str], Awaitable[str]]


@dataclass
class FallbackChain:
    tiers: list[tuple[str, Provider, float]]  # name, call, max seconds for this tier
    canned: str = (
        "We are experiencing high demand. Your request has been queued and an agent will follow up."
    )

    async def answer(self, prompt: str, deadline: Deadline) -> tuple[str, str]:
        for name, call, cap in self.tiers:
            budget = deadline.budget(1.0, cap)
            if budget <= 0:
                break
            try:
                return name, await asyncio.wait_for(call(prompt), timeout=budget)
            except (TimeoutError, ConnectionError, BulkheadFull):
                continue
        return "canned", self.canned


def degrade(load: float) -> dict[str, bool]:
    """Feature flags by load (0..1+): shed the expensive extras first."""
    return {
        "rerank": load < 0.6,
        "long_context": load < 0.75,
        "streaming_summary": load < 0.85,
        "accept_low_priority": load < 0.95,
    }
