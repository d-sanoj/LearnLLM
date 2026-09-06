import asyncio
import time
from typing import Any

import pytest

from worker_pool import Job, PermanentError, QueueFull, TransientError, WorkerPool

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


async def slow_double(x: int) -> int:
    await asyncio.sleep(0.05)
    return x * 2


async def test_parallel_workers_throughput() -> None:
    pool = WorkerPool(slow_double, workers=8)
    pool.start()
    start = time.perf_counter()
    for i in range(16):
        pool.submit(Job(str(i), i))
    await pool.drain()
    assert pool.results == {str(i): i * 2 for i in range(16)}
    assert time.perf_counter() - start < 0.4  # 16 jobs x 50 ms on 8 workers ~ 0.1 s


async def test_retries_and_dlq() -> None:
    calls: dict[str, int] = {}

    async def flaky(p: dict[str, Any]) -> str:
        calls[p["id"]] = calls.get(p["id"], 0) + 1
        if p["kind"] == "bad":
            raise PermanentError("invalid document")
        if p["kind"] == "flaky" and calls[p["id"]] < 3:
            raise TransientError("429")
        if p["kind"] == "down":
            raise TransientError("503")
        return "ok"

    pool = WorkerPool(flaky, workers=2, max_attempts=3, base_delay=0.001)
    pool.start()
    for kind in ("ok", "flaky", "bad", "down"):
        pool.submit(Job(kind, {"id": kind, "kind": kind}))
    await pool.drain()
    assert pool.results == {"ok": "ok", "flaky": "ok"}
    dead = {j.id: j for j in pool.dlq}
    assert dead["bad"].attempts == 1 and dead["bad"].error and "permanent" in dead["bad"].error
    assert dead["down"].attempts == 3
    assert pool.stats == {"done": 2, "retried": 4, "dead": 2, "rejected": 0}


async def test_backpressure() -> None:
    pool = WorkerPool(slow_double, workers=1, max_queue=2)
    pool.submit(Job("1", 1))
    pool.submit(Job("2", 2))
    with pytest.raises(QueueFull):
        pool.submit(Job("3", 3))
    assert pool.stats["rejected"] == 1
    pool.start()
    await pool.drain()
