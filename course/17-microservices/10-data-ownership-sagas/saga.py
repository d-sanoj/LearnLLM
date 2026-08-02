"""A choreographed saga with compensation, over a tiny synchronous event bus."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

Handler = Callable[[dict[str, Any]], None]


@dataclass
class Bus:
    handlers: dict[str, list[Handler]] = field(default_factory=lambda: defaultdict(list))
    history: list[str] = field(default_factory=list)

    def on(self, event: str, handler: Handler) -> None:
        self.handlers[event].append(handler)

    def emit(self, event: str, payload: dict[str, Any]) -> None:
        self.history.append(event)
        for h in list(self.handlers[event]):
            h(payload)


@dataclass
class Billing:
    bus: Bus
    credits: dict[str, int]

    def __post_init__(self) -> None:
        self.bus.on("EscalationRequested", self.reserve)
        self.bus.on("PriorityUpdateFailed", self.release)

    def reserve(self, p: dict[str, Any]) -> None:
        if self.credits.get(p["customer"], 0) < p["cost"]:
            self.bus.emit("CreditsRejected", p)
            return
        self.credits[p["customer"]] -= p["cost"]
        self.bus.emit("CreditsReserved", p)

    def release(self, p: dict[str, Any]) -> None:
        self.credits[p["customer"]] += p["cost"]
        self.bus.emit("CreditsReleased", p)


@dataclass
class Tickets:
    bus: Bus
    priority: dict[int, str]
    fail: bool = False

    def __post_init__(self) -> None:
        self.bus.on("CreditsReserved", self.raise_priority)

    def raise_priority(self, p: dict[str, Any]) -> None:
        if self.fail or p["ticket_id"] not in self.priority:
            self.bus.emit("PriorityUpdateFailed", p)
            return
        p["old_priority"] = self.priority[p["ticket_id"]]
        self.priority[p["ticket_id"]] = "urgent"
        self.bus.emit("PriorityRaised", p)


@dataclass
class Pager:
    bus: Bus
    pages: list[int] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.bus.on(
            "PriorityRaised", lambda p: self.pages.append(p["ticket_id"])
        )  # last: cannot be undone


def build(
    credits: dict[str, int], priority: dict[int, str], tickets_fail: bool = False
) -> tuple[Bus, Billing, Tickets, Pager]:
    bus = Bus()
    return bus, Billing(bus, credits), Tickets(bus, priority, tickets_fail), Pager(bus)
