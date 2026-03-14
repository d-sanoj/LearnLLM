import httpx
import pytest
from openai import AsyncOpenAI, OpenAI

from fake_server import API_KEY, BASE_URL, async_transport, transport
from streaming import astream_answer, parse_sse, stream_answer


def test_parse_sse_handles_comments_multiline_and_done():
    lines = [
        ": keep-alive",
        'data: {"a": 1}',
        "",
        'data: {"b":',
        "data:  2}",
        "",
        "data: [DONE]",
        "",
        'data: {"never": true}',
        "",
    ]
    assert list(parse_sse(lines)) == [{"a": 1}, {"b": 2}]


def test_stream_assembles_pieces_and_measures_ttft():
    client = OpenAI(
        api_key=API_KEY, base_url=BASE_URL, http_client=httpx.Client(transport=transport())
    )
    result = stream_answer(client, "my printer is jammed")
    assert result.text == "Echo: my printer is jammed"
    assert result.pieces == 5
    assert 0 <= result.ttft_s <= result.total_s


@pytest.mark.asyncio
async def test_async_stream_yields_pieces():
    client = AsyncOpenAI(
        api_key=API_KEY,
        base_url=BASE_URL,
        http_client=httpx.AsyncClient(transport=async_transport()),
    )
    pieces = [p async for p in astream_answer(client, "vpn down")]
    assert "".join(pieces) == "Echo: vpn down"
    assert len(pieces) == 3
