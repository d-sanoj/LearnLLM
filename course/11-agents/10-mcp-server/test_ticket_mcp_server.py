import json
from typing import Any

import pytest
from mcp.shared.memory import create_connected_server_and_client_session
from mcp.types import TextContent
from pydantic import AnyUrl

from ticket_mcp_server import TicketStore, build_server

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def text_of(result: Any) -> str:
    block = result.content[0]
    assert isinstance(block, TextContent)
    return block.text


async def test_list_tools_and_schema() -> None:
    async with create_connected_server_and_client_session(build_server()) as client:
        tools = {t.name: t for t in (await client.list_tools()).tools}
        assert set(tools) == {"create_ticket", "list_tickets", "close_ticket"}
        schema = tools["create_ticket"].inputSchema
        assert schema["required"] == ["title"]
        assert schema["properties"]["priority"]["enum"] == ["low", "normal", "high"]
        assert "reports a problem" in (tools["create_ticket"].description or "")


async def test_create_list_close() -> None:
    store = TicketStore()
    async with create_connected_server_and_client_session(build_server(store)) as client:
        created = await client.call_tool("create_ticket", {"title": "VPN down", "priority": "high"})
        assert not created.isError
        assert json.loads(text_of(created))["id"] == "T-1"
        await client.call_tool("close_ticket", {"ticket_id": "T-1"})
        assert store.tickets["T-1"].status == "closed"


async def test_tool_error_is_reported_not_raised() -> None:
    async with create_connected_server_and_client_session(build_server()) as client:
        result = await client.call_tool("close_ticket", {"ticket_id": "T-99"})
        assert result.isError
        assert "no ticket T-99" in text_of(result)


async def test_resource_and_prompt() -> None:
    store = TicketStore()
    store.create("Printer jam", "low")
    async with create_connected_server_and_client_session(build_server(store)) as client:
        res = await client.read_resource(AnyUrl("tickets://open"))
        contents = res.contents[0]
        assert getattr(contents, "text", "") == "T-1 [low] Printer jam"
        prompt = await client.get_prompt("triage", {"ticket_title": "Laptop on fire"})
        msg = prompt.messages[0].content
        assert isinstance(msg, TextContent) and "Laptop on fire" in msg.text
