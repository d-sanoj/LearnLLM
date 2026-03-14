import json

import httpx
import pytest
from openai import OpenAI

from fake_server import API_KEY, BASE_URL, transport
from tool_calling import TOOLS, execute, run_with_tools


@pytest.fixture
def client():
    return OpenAI(
        api_key=API_KEY, base_url=BASE_URL, http_client=httpx.Client(transport=transport())
    )


def test_schema_is_strict_json_schema():
    params = TOOLS[0]["function"]["parameters"]
    assert params["required"] == ["ticket_id"] and params["additionalProperties"] is False


def test_execute_validates_and_handles_unknown_tools():
    assert json.loads(execute("get_ticket_status", '{"ticket_id": 42}'))["assignee"] == "sam"
    assert "not found" in execute("get_ticket_status", '{"ticket_id": 1}')
    assert "unknown tool" in execute("delete_everything", "{}")
    assert "invalid arguments" in execute("get_ticket_status", '{"ticket_id": "42"}')
    assert "invalid arguments" in execute("get_ticket_status", "not json")


def test_full_loop_uses_tool_result(client):
    answer, transcript = run_with_tools(client, "What is the status of ticket 42?")
    assert "open" in answer and "sam" in answer
    roles = [m["role"] for m in transcript]
    assert roles == ["user", "assistant", "tool"]
    assert transcript[1]["tool_calls"][0]["id"] == transcript[2]["tool_call_id"]


def test_round_limit(client, monkeypatch):
    import tool_calling

    with pytest.raises(RuntimeError):
        tool_calling.run_with_tools(client, "ticket 42", max_rounds=1)
