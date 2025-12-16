import time

import pytest

from concurrent_calls import call_all


@pytest.mark.asyncio
async def test_results_keep_order():
    assert await call_all(["a", "b", "c"], delay=0.01) == ["A", "B", "C"]


@pytest.mark.asyncio
async def test_concurrency_limit_shapes_total_time():
    start = time.perf_counter()
    await call_all([f"p{i}" for i in range(10)], limit=5, delay=0.05)
    elapsed = time.perf_counter() - start
    assert 0.09 <= elapsed < 0.45  # two rounds of 50 ms, far below ten sequential calls


@pytest.mark.asyncio
async def test_failures_do_not_lose_other_results():
    out = await call_all(["ok", "boom", "fine"], delay=0.01)
    assert out == ["OK", "error: provider error", "FINE"]


@pytest.mark.asyncio
async def test_timeout_becomes_error_result():
    out = await call_all(["slow"], timeout=0.01, delay=0.2)
    assert out == ["error: timeout"]
