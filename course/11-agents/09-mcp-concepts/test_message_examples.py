import json
from pathlib import Path
from typing import Any

import jsonschema

MESSAGES: list[dict[str, Any]] = json.loads(
    (Path(__file__).parent / "message_examples.json").read_text()
)


def kind(msg: dict[str, Any]) -> str:
    if "method" in msg:
        return "request" if "id" in msg else "notification"
    return "response"


def test_jsonrpc_shape() -> None:
    for msg in MESSAGES:
        assert msg["jsonrpc"] == "2.0"
        if kind(msg) == "response":
            assert ("result" in msg) != ("error" in msg)
        if kind(msg) == "notification":
            assert "id" not in msg


def test_every_request_gets_one_response_in_order() -> None:
    pending: list[int] = []
    for msg in MESSAGES:
        if kind(msg) == "request":
            pending.append(msg["id"])
        elif kind(msg) == "response":
            assert msg["id"] == pending.pop(0)
    assert pending == []


def test_lifecycle_order() -> None:
    methods = [m.get("method") for m in MESSAGES if "method" in m]
    assert methods[:2] == ["initialize", "notifications/initialized"]
    assert MESSAGES[0]["params"]["protocolVersion"] == MESSAGES[1]["result"]["protocolVersion"]


def test_tool_call_matches_listed_schema() -> None:
    tools = {t["name"]: t for m in MESSAGES if "result" in m for t in m["result"].get("tools", [])}
    call = next(m for m in MESSAGES if m.get("method") == "tools/call")
    tool = tools[call["params"]["name"]]
    jsonschema.validate(call["params"]["arguments"], tool["inputSchema"])
