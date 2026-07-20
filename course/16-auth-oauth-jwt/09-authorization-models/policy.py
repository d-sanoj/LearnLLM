"""A small attribute-based policy engine with default deny and deny-overrides."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

Attrs = dict[str, Any]
Condition = Callable[[Attrs, Attrs, Attrs], bool]
LEVELS = {"public": 0, "internal": 1, "confidential": 2}


@dataclass(frozen=True)
class Rule:
    name: str
    effect: str  # "allow" | "deny"
    actions: frozenset[str]
    condition: Condition


@dataclass(frozen=True)
class Decision:
    allowed: bool
    rule: str


def evaluate(
    rules: list[Rule], subject: Attrs, action: str, resource: Attrs, context: Attrs | None = None
) -> Decision:
    ctx = context or {}
    matched = [r for r in rules if action in r.actions and r.condition(subject, resource, ctx)]
    for r in matched:
        if r.effect == "deny":
            return Decision(False, r.name)
    for r in matched:
        if r.effect == "allow":
            return Decision(True, r.name)
    return Decision(False, "default-deny")


def _other_tenant(s: Attrs, r: Attrs, c: Attrs) -> bool:
    return s.get("tenant") != r.get("tenant") and not (
        s.get("role") == "support" and c.get("ticket")
    )


def _cleared(s: Attrs, r: Attrs, c: Attrs) -> bool:
    return LEVELS[s.get("clearance", "public")] >= LEVELS[r.get("classification", "public")]


def _owner(s: Attrs, r: Attrs, c: Attrs) -> bool:
    return r.get("owner") == s.get("id")


def _support_with_ticket(s: Attrs, r: Attrs, c: Attrs) -> bool:
    return s.get("role") == "support" and bool(c.get("ticket"))


POLICY = [
    Rule("tenant-isolation", "deny", frozenset({"read", "edit", "delete"}), _other_tenant),
    Rule("read-if-cleared", "allow", frozenset({"read"}), _cleared),
    Rule("owner-edits-own", "allow", frozenset({"edit", "delete"}), _owner),
    Rule("break-glass-read", "allow", frozenset({"read"}), _support_with_ticket),
]
