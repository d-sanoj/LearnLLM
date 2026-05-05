"""A minimal tool-calling agent loop with stop conditions and traces."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolCall:
    name: str
    arguments: dict[str, Any]


@dataclass
class Reply:
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)


@dataclass
class Step:
    reply: Reply
    results: list[str]


@dataclass
class AgentResult:
    answer: str | None
    stop_reason: str
    steps: list[Step]


LLM = Callable[[list[dict[str, Any]]], Reply]


class ScriptedLLM:
    def __init__(self, replies: list[Reply]) -> None:
        self.replies = list(replies)
        self.seen: list[list[dict[str, Any]]] = []

    def __call__(self, messages: list[dict[str, Any]]) -> Reply:
        self.seen.append([dict(m) for m in messages])
        return self.replies.pop(0) if self.replies else Reply(tool_calls=[ToolCall("noop", {})])


class Agent:
    def __init__(
        self,
        llm: LLM,
        tools: dict[str, Callable[..., Any]],
        max_steps: int = 6,
        system: str = "You are a helpful assistant. Use tools when needed.",
    ) -> None:
        self.llm, self.tools, self.max_steps, self.system = llm, tools, max_steps, system

    def _execute(self, call: ToolCall) -> str:
        fn = self.tools.get(call.name)
        if fn is None:
            return f"error: unknown tool {call.name}"
        try:
            return json.dumps(fn(**call.arguments))
        except Exception as e:  # tool errors are observations, not crashes
            return f"error: {type(e).__name__}: {e}"

    def run(self, goal: str) -> AgentResult:
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": self.system},
            {"role": "user", "content": goal},
        ]
        steps: list[Step] = []
        seen_calls: set[str] = set()
        for _ in range(self.max_steps):
            reply = self.llm(messages)
            if not reply.tool_calls:
                steps.append(Step(reply, []))
                return AgentResult(reply.text, "final_answer", steps)
            messages.append(
                {"role": "assistant", "tool_calls": [c.__dict__ for c in reply.tool_calls]}
            )
            results: list[str] = []
            for call in reply.tool_calls:
                key = f"{call.name}:{json.dumps(call.arguments, sort_keys=True)}"
                if key in seen_calls:
                    steps.append(Step(reply, results))
                    return AgentResult(None, "repeated_call", steps)
                seen_calls.add(key)
                result = self._execute(call)
                results.append(result)
                messages.append({"role": "tool", "name": call.name, "content": result})
            steps.append(Step(reply, results))
        return AgentResult(None, "max_steps", steps)


def get_order(order_id: str) -> dict[str, str]:
    orders = {"A1": {"status": "shipped", "carrier": "DHL"}}
    if order_id not in orders:
        raise KeyError(f"no order {order_id}")
    return orders[order_id]


def track(carrier: str) -> dict[str, str]:
    return {"eta": "tomorrow"} if carrier == "DHL" else {"eta": "unknown"}
