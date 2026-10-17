"""Agent tools with schemas, scopes and approval flags."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from support_platform.auth import Principal
from support_platform.db import Repository
from support_platform.retrieval import HybridRetriever

CATEGORIES = ["billing", "technical", "shipping", "account", "other"]


@dataclass
class ToolContext:
    principal: Principal
    repo: Repository
    retriever: HybridRetriever
    user_id: int


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    parameters: dict[str, Any]
    scope: str
    needs_approval: bool
    func: Callable[..., dict[str, Any]]


def search_knowledge(ctx: ToolContext, query: str) -> dict[str, Any]:
    hits = ctx.retriever.search(ctx.principal.tenant, query, k=3)
    return {
        "results": [
            {
                "n": i,
                "title": h.record.title,
                "heading": h.record.heading,
                "source": h.record.source,
                "snippet": h.record.text,
                "relevance": round(h.relevance, 3),
            }
            for i, h in enumerate(hits, start=1)
            if h.relevance >= 0.2
        ]
    }


def create_ticket(
    ctx: ToolContext, subject: str, body: str, category: str = "other", priority: str = "normal"
) -> dict[str, Any]:
    t = ctx.repo.create_ticket(ctx.principal.tenant, ctx.user_id, subject, body, category, priority)
    return {"ticket_id": t.id, "status": t.status}


def ticket_status(ctx: ToolContext, ticket_id: int) -> dict[str, Any]:
    t = ctx.repo.get_ticket(ctx.principal.tenant, ticket_id)
    if t is None or ("tickets:read" not in ctx.principal.scopes and t.user_id != ctx.user_id):
        return {"error": f"ticket {ticket_id} not found"}
    return {"ticket_id": t.id, "status": t.status, "subject": t.subject}


TOOLS: dict[str, ToolSpec] = {
    t.name: t
    for t in [
        ToolSpec(
            "search_knowledge",
            "Search the help centre",
            {"type": "object", "required": ["query"], "properties": {"query": {"type": "string"}}},
            "ask",
            False,
            search_knowledge,
        ),
        ToolSpec(
            "create_ticket",
            "Open a support ticket",
            {
                "type": "object",
                "required": ["subject", "body"],
                "properties": {
                    "subject": {"type": "string"},
                    "body": {"type": "string"},
                    "category": {"type": "string", "enum": CATEGORIES},
                    "priority": {"type": "string", "enum": ["low", "normal", "high"]},
                },
            },
            "tickets:create",
            True,
            create_ticket,
        ),
        ToolSpec(
            "ticket_status",
            "Look up a ticket",
            {
                "type": "object",
                "required": ["ticket_id"],
                "properties": {"ticket_id": {"type": "integer"}},
            },
            "tickets:read:own",
            False,
            ticket_status,
        ),
    ]
}
PY_TYPES: dict[str, type | tuple[type, ...]] = {"string": str, "integer": int}


def validate_args(spec: ToolSpec, args: dict[str, Any]) -> list[str]:
    props = spec.parameters["properties"]
    errors = [f"missing {name}" for name in spec.parameters["required"] if name not in args]
    for name, value in args.items():
        if name not in props:
            errors.append(f"unexpected {name}")
            continue
        expected = PY_TYPES[props[name]["type"]]
        if not isinstance(value, expected) or isinstance(value, bool):
            errors.append(f"{name} must be {props[name]['type']}")
        elif "enum" in props[name] and value not in props[name]["enum"]:
            errors.append(f"{name} must be one of {props[name]['enum']}")
    return errors
