"""Tool-calling helpdesk agent with approvals, limits, traces and scenario evaluation."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from helpdesk.tools import SIDE_EFFECTS, Tickets, search_kb


@dataclass
class Call:
    tool: str
    args: dict[str, Any]


@dataclass
class Reply:
    text: str = ""
    calls: list[Call] = field(default_factory=list)


class LLM(Protocol):
    def __call__(self, messages: list[dict[str, Any]]) -> Reply: ...


class ScriptedLLM:
    def __init__(self, replies: list[Reply]) -> None:
        self.replies = list(replies)

    def __call__(self, messages: list[dict[str, Any]]) -> Reply:
        return (
            self.replies.pop(0)
            if self.replies
            else Reply(calls=[Call("search_kb", {"query": "?"})])
        )


@dataclass
class TraceStep:
    tool: str
    args: dict[str, Any]
    result: str


@dataclass
class Run:
    answer: str | None
    stop: str
    trace: list[TraceStep]


class HelpdeskAgent:
    def __init__(
        self,
        llm: LLM,
        tickets: Tickets,
        approve: Callable[[str, dict[str, Any]], bool] = lambda t, a: False,
        max_steps: int = 5,
    ) -> None:
        self.llm, self.approve, self.max_steps = llm, approve, max_steps
        self.tools: dict[str, Callable[..., Any]] = {
            "search_kb": search_kb,
            "create_ticket": tickets.create_ticket,
            "get_ticket_status": tickets.get_ticket_status,
            "reset_password": tickets.reset_password,
        }

    def _run_tool(self, call: Call) -> str:
        if call.tool not in self.tools:
            return f"error: tool {call.tool} not allowed"
        if call.tool in SIDE_EFFECTS and not self.approve(call.tool, call.args):
            return "error: action requires human approval, which was not given"
        try:
            return json.dumps(self.tools[call.tool](**call.args))
        except Exception as e:
            return f"error: {e}"

    def run(self, question: str) -> Run:
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": "You are an IT helpdesk agent. Cite KB ids."},
            {"role": "user", "content": question},
        ]
        trace: list[TraceStep] = []
        for _ in range(self.max_steps):
            reply = self.llm(messages)
            if not reply.calls:
                return Run(reply.text, "answer", trace)
            for call in reply.calls:
                result = self._run_tool(call)
                trace.append(TraceStep(call.tool, call.args, result))
                messages.append({"role": "tool", "name": call.tool, "content": result})
        return Run(None, "max_steps", trace)


@dataclass
class Scenario:
    name: str
    question: str
    script: list[Reply]
    expect_in_answer: str
    expect_tools: list[str]
    approve: bool = False


def evaluate(scenarios: list[Scenario]) -> dict[str, float]:
    passed, steps = 0, 0
    for sc in scenarios:
        decision = sc.approve

        def approve(tool: str, args: dict[str, Any], decision: bool = decision) -> bool:
            return decision

        agent = HelpdeskAgent(ScriptedLLM(sc.script), Tickets(), approve=approve)
        run = agent.run(sc.question)
        steps += len(run.trace)
        ok = run.answer is not None and sc.expect_in_answer in run.answer
        passed += ok and [t.tool for t in run.trace] == sc.expect_tools
    return {"success_rate": passed / len(scenarios), "avg_tool_calls": steps / len(scenarios)}
