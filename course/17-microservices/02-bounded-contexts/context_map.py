"""Bounded contexts, dependencies and checks: cycles, blast radius, event ownership."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ContextMap:
    deps: dict[str, set[str]] = field(default_factory=dict)  # context -> contexts it depends on
    events: dict[str, set[str]] = field(default_factory=dict)  # context -> events it publishes

    def add(
        self, name: str, depends_on: set[str] | None = None, publishes: set[str] | None = None
    ) -> None:
        self.deps[name] = set(depends_on or ())
        self.events[name] = set(publishes or ())

    def find_cycle(self) -> list[str] | None:
        state: dict[str, int] = {}
        stack: list[str] = []

        def visit(node: str) -> list[str] | None:
            state[node] = 1
            stack.append(node)
            for nxt in sorted(self.deps.get(node, ())):
                if state.get(nxt) == 1:
                    return stack[stack.index(nxt) :] + [nxt]
                if nxt not in state and (cycle := visit(nxt)):
                    return cycle
            state[node] = 2
            stack.pop()
            return None

        for n in sorted(self.deps):
            if n not in state and (cycle := visit(n)):
                return cycle
        return None

    def affected_by(self, changed: str) -> set[str]:
        """Contexts that (transitively) depend on `changed`."""
        out: set[str] = set()
        frontier = [changed]
        while frontier:
            cur = frontier.pop()
            for ctx, ds in self.deps.items():
                if cur in ds and ctx not in out:
                    out.add(ctx)
                    frontier.append(ctx)
        return out

    def event_owners(self) -> dict[str, list[str]]:
        owners: dict[str, list[str]] = {}
        for ctx, evs in self.events.items():
            for e in evs:
                owners.setdefault(e, []).append(ctx)
        return owners

    def problems(self) -> list[str]:
        out = []
        if cycle := self.find_cycle():
            out.append("cycle: " + " -> ".join(cycle))
        for ctx, ds in self.deps.items():
            for d in ds - set(self.deps):
                out.append(f"{ctx} depends on unknown context {d}")
        for event, owners in self.event_owners().items():
            if len(owners) > 1:
                out.append(f"event {event} published by several contexts: {sorted(owners)}")
        return out


def platform() -> ContextMap:
    m = ContextMap()
    m.add("identity", publishes={"UserInvited"})
    m.add("ticketing", {"identity"}, {"TicketOpened", "ReplySent", "TicketResolved"})
    m.add("triage", set(), {"TicketTriaged", "ReplyDrafted"})
    m.add("knowledge", set(), {"ArticlePublished"})
    m.add("gateway", {"ticketing", "triage", "identity"})
    return m
