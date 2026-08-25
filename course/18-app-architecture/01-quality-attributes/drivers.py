"""Quality attribute scenarios, a utility tree and driver ranking."""

from __future__ import annotations

import re
from dataclasses import dataclass

RANK = {"H": 3, "M": 2, "L": 1}
CONFLICTS = {
    frozenset({"performance", "output_quality"}): "bigger models answer better but slower",
    frozenset({"cost", "output_quality"}): "quality usually costs more tokens or larger models",
    frozenset({"security", "performance"}): "extra checks add latency",
    frozenset({"availability", "cost"}): "redundancy costs money",
}


@dataclass(frozen=True)
class Scenario:
    attribute: str
    source: str
    stimulus: str
    artifact: str
    environment: str
    response: str
    measure: str
    importance: str = "M"
    difficulty: str = "M"

    def problems(self) -> list[str]:
        out = [f"empty {name}" for name, value in vars(self).items() if not str(value).strip()]
        if not re.search(r"\d", self.measure):
            out.append("response measure must contain a number")
        if self.importance not in RANK or self.difficulty not in RANK:
            out.append("importance and difficulty must be H, M or L")
        return out

    @property
    def priority(self) -> tuple[int, int]:
        return RANK[self.importance], RANK[self.difficulty]


def utility_tree(scenarios: list[Scenario]) -> dict[str, list[Scenario]]:
    tree: dict[str, list[Scenario]] = {}
    for s in sorted(scenarios, key=lambda s: s.priority, reverse=True):
        tree.setdefault(s.attribute, []).append(s)
    return tree


def drivers(scenarios: list[Scenario]) -> list[Scenario]:
    """Architectural drivers: scenarios ranked (H, H) first, then (H, M)."""
    return [
        s for s in sorted(scenarios, key=lambda s: s.priority, reverse=True) if s.priority >= (3, 2)
    ]


def conflicts(scenarios: list[Scenario]) -> list[str]:
    attrs = {s.attribute for s in drivers(scenarios)}
    return sorted(reason for pair, reason in CONFLICTS.items() if pair <= attrs)


PLATFORM = [
    Scenario(
        "performance",
        "agent",
        "opens ticket",
        "triage service",
        "50 tickets/min",
        "triage shown",
        "p95 <= 8 s",
        "H",
        "H",
    ),
    Scenario(
        "output_quality",
        "QA reviewer",
        "weekly sample of 200",
        "triage labels",
        "production",
        "labels compared",
        ">= 85% agreement",
        "H",
        "H",
    ),
    Scenario(
        "availability",
        "customer",
        "submits ticket",
        "tickets service",
        "one zone down",
        "ticket accepted",
        "99.9% monthly",
        "H",
        "M",
    ),
    Scenario(
        "security",
        "tenant A user",
        "requests tenant B ticket",
        "API",
        "normal",
        "request denied and logged",
        "100% of attempts",
        "H",
        "L",
    ),
    Scenario(
        "modifiability",
        "developer",
        "adds LLM provider",
        "LLM port",
        "design time",
        "provider live",
        "<= 2 days",
        "M",
        "L",
    ),
]
