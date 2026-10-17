"""Tool-using agent with scope checks, argument validation, approval gates and a step limit."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from typing import Any, Protocol

from support_platform.tools import TOOLS, ToolContext, ToolSpec, validate_args


class Planner(Protocol):
    def next(self, transcript: list[dict[str, Any]]) -> dict[str, Any]: ...


CATEGORY_WORDS = {
    "billing": ["charge", "refund", "invoice", "card"],
    "technical": ["crash", "error", "bug", "upload"],
    "shipping": ["parcel", "delivery", "order"],
    "account": ["password", "login", "account"],
}


def guess_category(text: str) -> str:
    t = text.lower()
    return next((c for c, words in CATEGORY_WORDS.items() if any(w in t for w in words)), "other")


class RuleBasedPlanner:
    """Deterministic planner used offline; an LLM planner returns the same decision shapes."""

    def next(self, transcript: list[dict[str, Any]]) -> dict[str, Any]:
        message = transcript[0]["content"]
        last = transcript[-1]
        if last["role"] == "user":
            if (
                m := re.search(r"ticket\s*#?(\d+)", message, flags=re.I)
            ) and "status" in message.lower():
                return {"tool": "ticket_status", "args": {"ticket_id": int(m.group(1))}}
            if re.search(r"\b(open|create|file|raise)\b.*\bticket\b", message, flags=re.I):
                subject = re.sub(
                    r"(?i)^(please )?(open|create|file|raise)( me)? a ticket( about| for)?:?\s*",
                    "",
                    message,
                )
                return {
                    "tool": "create_ticket",
                    "args": {
                        "subject": subject[:80] or "Support request",
                        "body": message,
                        "category": guess_category(message),
                    },
                }
            return {"tool": "search_knowledge", "args": {"query": message}}
        result = last["content"]
        if "error" in result:
            return {"answer": f"Sorry, I couldn't do that: {result['error']}."}
        if last["name"] == "search_knowledge":
            if not result["results"]:
                return {
                    "answer": "I couldn't find this in the help centre. Shall I open a ticket for you?"
                }
            top = result["results"][0]
            return {"answer": f"{top['snippet']} [1: {top['title']} > {top['heading']}]"}
        if last["name"] == "create_ticket":
            return {"answer": f"I've opened ticket #{result['ticket_id']} for you."}
        return {
            "answer": f"Ticket #{result['ticket_id']} ({result['subject']}) is {result['status']}."
        }


def approval_id(tool: str, args: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps([tool, args], sort_keys=True).encode()).hexdigest()[:16]


@dataclass
class AgentResult:
    answer: str
    steps: list[dict[str, Any]] = field(default_factory=list)
    pending_approval: dict[str, Any] | None = None


class Agent:
    def __init__(
        self, planner: Planner, tools: dict[str, ToolSpec] | None = None, max_steps: int = 4
    ) -> None:
        self.planner, self.tools, self.max_steps = planner, tools or TOOLS, max_steps
        self.audit: list[dict[str, Any]] = []

    def run(self, ctx: ToolContext, message: str, approve: str | None = None) -> AgentResult:
        transcript: list[dict[str, Any]] = [{"role": "user", "content": message}]
        steps: list[dict[str, Any]] = []
        for _ in range(self.max_steps):
            decision = self.planner.next(transcript)
            if "answer" in decision:
                return AgentResult(decision["answer"], steps)
            name, args = decision["tool"], decision.get("args", {})
            spec = self.tools.get(name)
            if spec is None:
                result: dict[str, Any] = {"error": f"unknown tool {name}"}
            elif spec.scope not in ctx.principal.scopes:
                result = {"error": f"not allowed to use {name}"}
            elif errors := validate_args(spec, args):
                result = {"error": "; ".join(errors)}
            elif spec.needs_approval and approve != approval_id(name, args):
                pending = {"tool": name, "args": args, "approval_id": approval_id(name, args)}
                return AgentResult(
                    f"Please confirm: {spec.description.lower()} with {args}.", steps, pending
                )
            else:
                result = spec.func(ctx, **args)
            steps.append({"tool": name, "args": args, "result": result})
            self.audit.append(
                {
                    "tenant": ctx.principal.tenant,
                    "sub": ctx.principal.sub,
                    "tool": name,
                    "args": args,
                    "ok": "error" not in result,
                }
            )
            transcript.append({"role": "tool", "name": name, "content": result})
        return AgentResult("I couldn't finish that within the allowed number of steps.", steps)
