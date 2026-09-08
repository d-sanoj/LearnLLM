import ast
import asyncio
from pathlib import Path

import pytest

from reliability import Bulkhead, BulkheadFull, Deadline, FallbackChain, degrade

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


async def hangs(prompt: str) -> str:
    await asyncio.sleep(10)
    return "late"


async def down(prompt: str) -> str:
    raise ConnectionError("provider outage")


async def small_model(prompt: str) -> str:
    await asyncio.sleep(0.01)
    return f"short answer to {prompt}"


async def test_fallback_chain_reports_tier() -> None:
    chain = FallbackChain(
        [("primary", hangs, 0.1), ("secondary", down, 0.1), ("small", small_model, 0.5)]
    )
    tier, text = await chain.answer("refunds", Deadline(2.0))
    assert tier == "small" and text.startswith("short answer")


async def test_canned_when_deadline_spent() -> None:
    chain = FallbackChain([("primary", hangs, 5.0), ("small", small_model, 5.0)])
    tier, _ = await chain.answer("x", Deadline(0.1))
    assert tier == "canned"


async def test_bulkhead_isolates() -> None:
    bh = Bulkhead(limit=2, max_wait=0.02)
    slow = [asyncio.create_task(bh.run(lambda: hangs("x"))) for _ in range(2)]
    await asyncio.sleep(0.01)
    with pytest.raises(BulkheadFull):
        await bh.run(lambda: small_model("y"))
    for t in slow:
        t.cancel()
    await asyncio.gather(*slow, return_exceptions=True)
    assert (await bh.run(lambda: small_model("y"))).startswith("short")
