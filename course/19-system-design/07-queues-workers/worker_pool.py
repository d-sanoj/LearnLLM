"""Asyncio worker pool with bounded queue, retries, dead-letter queue and backpressure."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any


class TransientError(Exception):
    """Worth retrying: timeouts, 429, 503."""


class PermanentError(Exception):
    """Not worth retrying: invalid input, 400."""


class QueueFull(Exception):
    pass


@dataclass
class Job:
    id: str
    payload: Any
    attempts: int = 0
    error: str | None = None


@dataclass
class WorkerPool:
    handler: Callable[[Any], Awaitable[Any]]
    workers: int = 4
    max_queue: int = 100
    max_attempts: int = 3
    base_delay: float = 0.01
    results: dict[str, Any] = field(default_factory=dict)
    dlq: list[Job] = field(default_factory=list)
    stats: dict[str, int] = field(
        default_factory=lambda: {"done": 0, "retried": 0, "dead": 0, "rejected": 0}
    )

    def __post_init__(self) -> None:
        self.queue: asyncio.Queue[Job] = asyncio.Queue(maxsize=self.max_queue)
        self._tasks: list[asyncio.Task[None]] = []

    def submit(self, job: Job) -> None:
        try:
            self.queue.put_nowait(job)
        except asyncio.QueueFull as exc:
            self.stats["rejected"] += 1
            raise QueueFull("queue full: retry later") from exc

    async def _worker(self) -> None:
        while True:
            job = await self.queue.get()
            try:
                await self._run(job)
            finally:
                self.queue.task_done()

    async def _run(self, job: Job) -> None:
        while True:
            job.attempts += 1
            try:
                self.results[job.id] = await self.handler(job.payload)
                self.stats["done"] += 1
                return
            except PermanentError as exc:
                job.error = f"permanent: {exc}"
            except TransientError as exc:
                if job.attempts < self.max_attempts:
                    self.stats["retried"] += 1
                    await asyncio.sleep(self.base_delay * 2 ** (job.attempts - 1))
                    continue
                job.error = f"gave up after {job.attempts}: {exc}"
            self.dlq.append(job)
            self.stats["dead"] += 1
            return

    def start(self) -> None:
        self._tasks = [asyncio.create_task(self._worker()) for _ in range(self.workers)]

    async def drain(self) -> None:
        await self.queue.join()
        for t in self._tasks:
            t.cancel()
        await asyncio.gather(*self._tasks, return_exceptions=True)
