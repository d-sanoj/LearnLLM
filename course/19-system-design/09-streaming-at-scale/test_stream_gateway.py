import asyncio
from collections.abc import AsyncIterator

import pytest

from stream_gateway import asgi_get, create_app, load_test

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


async def test_event_format() -> None:
    r = await asgi_get(create_app(), "/stream", {"prompt": "hi"})
    assert r.status == 200
    assert r.events[0] == ("token", {"i": 1, "text": "tok0 "})
    assert r.events[-1] == ("done", {"tokens": 20})
    assert (
        r.ttft is not None and r.ttft < r.total
    )  # first token arrived before the end: it streamed


async def test_idle_timeout() -> None:
    async def stalls(prompt: str) -> AsyncIterator[str]:
        yield "a "
        await asyncio.sleep(5)
        yield "never "

    r = await asgi_get(create_app(stalls, idle_timeout=0.1), "/stream", {"prompt": "x"})
    assert r.events == [("token", {"i": 1, "text": "a "}), ("error", {"reason": "idle timeout"})]


async def slow(prompt: str) -> AsyncIterator[str]:
    for i in range(1000):
        await asyncio.sleep(0.01)
        yield f"{i} "


async def test_concurrency_limit() -> None:
    app = create_app(slow, max_per_tenant=1)
    first = asyncio.create_task(
        asgi_get(app, "/stream", {"prompt": "x"}, {"x-tenant": "a"}, disconnect_after_tokens=20)
    )
    await asyncio.sleep(0.05)
    second = await asgi_get(
        app, "/stream", {"prompt": "x"}, {"x-tenant": "a"}, disconnect_after_tokens=1
    )
    other = await asgi_get(
        app, "/stream", {"prompt": "x"}, {"x-tenant": "b"}, disconnect_after_tokens=1
    )
    assert second.status == 429 and other.status == 200
    await first


async def test_disconnect_cancels_upstream() -> None:
    app = create_app(slow)
    r = await asgi_get(app, "/stream", {"prompt": "x"}, disconnect_after_tokens=3)
    assert r.total < 2  # did not wait for 1000 tokens
    assert app.state.cancelled == 1


async def test_load_50_streams() -> None:
    result = await load_test(create_app(max_per_tenant=10), streams=50, tenants=5)
    assert result["streams"] == 50
    assert result["max_ttft_s"] < result["max_total_s"] < 5
