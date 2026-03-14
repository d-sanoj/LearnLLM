"""An in-process fake of an OpenAI-compatible chat completions server.

It plugs into httpx (and therefore the OpenAI SDK) through ``httpx.MockTransport``,
so tests run offline, instantly and for free. Behaviour is driven by the last user message:

- contains ``RATE_LIMIT``   -> 429 with a Retry-After header
- contains ``SERVER_ERROR`` -> 500
- contains ``REFUSE``       -> a refusal (structured outputs)
- tools supplied            -> calls the first tool, then answers using the tool result
- ``response_format`` with a JSON schema -> JSON built from the schema
- otherwise                 -> "Echo: <message>"
"""

from __future__ import annotations

import json
import re
import time
from typing import Any

import httpx

API_KEY = "test-key"
BASE_URL = "https://fake-llm.local/v1"


def _error(
    status: int, message: str, code: str, headers: dict[str, str] | None = None
) -> httpx.Response:
    body = {"error": {"message": message, "type": "invalid_request_error", "code": code}}
    return httpx.Response(status, json=body, headers=headers)


def _example_for(schema: dict[str, Any], defs: dict[str, Any]) -> Any:
    if "$ref" in schema:
        return _example_for(defs[schema["$ref"].split("/")[-1]], defs)
    if "enum" in schema:
        return schema["enum"][0]
    if "anyOf" in schema:
        return _example_for(schema["anyOf"][0], defs)
    kind = schema.get("type")
    if kind == "object":
        return {k: _example_for(v, defs) for k, v in schema.get("properties", {}).items()}
    if kind == "array":
        return [_example_for(schema.get("items", {}), defs)]
    return {"integer": 1, "number": 1.0, "boolean": True, "null": None}.get(str(kind), "example")


def _reply(body: dict[str, Any]) -> dict[str, Any]:
    messages = body["messages"]
    last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
    message: dict[str, Any] = {"role": "assistant", "content": None, "refusal": None}
    finish = "stop"
    tool_results = [m for m in messages if m["role"] == "tool"]
    fmt = body.get("response_format") or {}
    if "REFUSE" in last_user:
        message["refusal"] = "I can't help with that request."
    elif body.get("tools") and not tool_results:
        fn = body["tools"][0]["function"]
        digits = re.findall(r"\d+", last_user)
        args = {"ticket_id": int(digits[0]) if digits else 0}
        message["tool_calls"] = [
            {
                "id": "call_1",
                "type": "function",
                "function": {"name": fn["name"], "arguments": json.dumps(args)},
            }
        ]
        finish = "tool_calls"
    elif tool_results:
        message["content"] = f"According to the tool: {tool_results[-1]['content']}"
    elif fmt.get("type") == "json_schema":
        schema = fmt["json_schema"]["schema"]
        message["content"] = json.dumps(_example_for(schema, schema.get("$defs", {})))
    else:
        message["content"] = f"Echo: {last_user}"
    prompt_tokens = sum(len(str(m.get("content") or "").split()) for m in messages)
    completion_tokens = len(str(message["content"] or "").split()) or 1
    return {
        "id": "chatcmpl-fake",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": body["model"],
        "choices": [{"index": 0, "message": message, "finish_reason": finish, "logprobs": None}],
        "usage": {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
        },
    }


def _stream(reply: dict[str, Any]) -> bytes:
    text = reply["choices"][0]["message"]["content"] or ""
    base = {
        "id": reply["id"],
        "object": "chat.completion.chunk",
        "created": reply["created"],
        "model": reply["model"],
    }
    chunks = [{"index": 0, "delta": {"role": "assistant", "content": ""}, "finish_reason": None}]
    chunks += [
        {"index": 0, "delta": {"content": piece}, "finish_reason": None}
        for piece in re.findall(r"\S+\s*", text)
    ]
    chunks.append({"index": 0, "delta": {}, "finish_reason": "stop"})
    lines = [f"data: {json.dumps({**base, 'choices': [c]})}\n\n" for c in chunks]
    return ("".join(lines) + "data: [DONE]\n\n").encode()


def handler(request: httpx.Request) -> httpx.Response:
    if request.headers.get("authorization") != f"Bearer {API_KEY}":
        return _error(401, "Incorrect API key provided.", "invalid_api_key")
    if request.url.path != "/v1/chat/completions" or request.method != "POST":
        return _error(404, "Not found.", "not_found")
    body = json.loads(request.content)
    last_user = next((m["content"] for m in reversed(body["messages"]) if m["role"] == "user"), "")
    if "RATE_LIMIT" in last_user:
        return _error(429, "Rate limit reached.", "rate_limit_exceeded", {"retry-after": "2"})
    if "SERVER_ERROR" in last_user:
        return _error(500, "The server had an error.", "server_error")
    reply = _reply(body)
    if body.get("stream"):
        return httpx.Response(
            200, content=_stream(reply), headers={"content-type": "text/event-stream"}
        )
    return httpx.Response(200, json=reply)


def transport() -> httpx.MockTransport:
    return httpx.MockTransport(handler)


def async_transport() -> httpx.MockTransport:
    async def async_handler(request: httpx.Request) -> httpx.Response:
        await request.aread()
        return handler(request)

    return httpx.MockTransport(async_handler)
