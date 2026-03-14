"""Tool calling: schemas, a registry, and the request/execute/respond loop."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

from openai import OpenAI

TICKETS = {42: {"status": "open", "assignee": "sam"}, 7: {"status": "closed", "assignee": "ana"}}


def get_ticket_status(ticket_id: int) -> dict[str, Any]:
    ticket = TICKETS.get(ticket_id)
    if ticket is None:
        return {"error": f"ticket {ticket_id} not found"}
    return {"ticket_id": ticket_id, **ticket}


TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_ticket_status",
            "description": "Look up the current status and assignee of a support ticket.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "integer", "description": "Numeric ticket ID"}
                },
                "required": ["ticket_id"],
                "additionalProperties": False,
            },
        },
    }
]
REGISTRY: dict[str, Callable[..., dict[str, Any]]] = {"get_ticket_status": get_ticket_status}


def execute(name: str, arguments: str) -> str:
    fn = REGISTRY.get(name)
    if fn is None:
        return json.dumps({"error": f"unknown tool {name}"})
    try:
        args = json.loads(arguments)
        if not isinstance(args.get("ticket_id"), int):
            raise ValueError("ticket_id must be an integer")
        return json.dumps(fn(**args))
    except (ValueError, TypeError) as exc:
        return json.dumps({"error": f"invalid arguments: {exc}"})


def run_with_tools(
    client: OpenAI, question: str, model: str = "demo-model", max_rounds: int = 3
) -> tuple[str, list[dict[str, Any]]]:
    messages: list[dict[str, Any]] = [{"role": "user", "content": question}]
    for _ in range(max_rounds):
        response = client.chat.completions.create(model=model, messages=messages, tools=TOOLS)  # type: ignore[arg-type]
        message = response.choices[0].message
        if not message.tool_calls:
            return message.content or "", messages
        messages.append(message.model_dump(exclude_none=True))
        for call in message.tool_calls:
            fn = getattr(call, "function", None)
            if fn is None:
                continue
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": execute(fn.name, fn.arguments)}
            )
    raise RuntimeError(f"no final answer after {max_rounds} rounds")
