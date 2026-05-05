"""A tiny state-graph engine with conditional edges, checkpoints and interrupts."""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any

END = "__end__"
State = dict[str, Any]
Node = Callable[[State], State]


class RecursionLimit(Exception):
    pass


@dataclass
class Checkpoint:
    state: State
    next_node: str


@dataclass
class RunResult:
    state: State
    status: str  # "done" or "interrupted"
    next_node: str | None = None


@dataclass
class Graph:
    nodes: dict[str, Node] = field(default_factory=dict)
    edges: dict[str, str] = field(default_factory=dict)
    conditional: dict[str, Callable[[State], str]] = field(default_factory=dict)
    entry: str = ""
    interrupt_before: set[str] = field(default_factory=set)
    checkpoints: dict[str, Checkpoint] = field(default_factory=dict)

    def add_node(self, name: str, fn: Node) -> Graph:
        self.nodes[name] = fn
        self.entry = self.entry or name
        return self

    def add_edge(self, src: str, dst: str) -> Graph:
        self.edges[src] = dst
        return self

    def add_conditional_edge(self, src: str, router: Callable[[State], str]) -> Graph:
        self.conditional[src] = router
        return self

    def _next(self, node: str, state: State) -> str:
        if node in self.conditional:
            return self.conditional[node](state)
        return self.edges.get(node, END)

    def run(self, state: State, thread_id: str, limit: int = 10, resume: bool = False) -> RunResult:
        if resume:
            cp = self.checkpoints[thread_id]
            state, node, skip_interrupt = deepcopy(cp.state), cp.next_node, True
        else:
            node, skip_interrupt = self.entry, False
        for _ in range(limit):
            if node == END:
                return RunResult(state, "done")
            if node in self.interrupt_before and not skip_interrupt:
                self.checkpoints[thread_id] = Checkpoint(deepcopy(state), node)
                return RunResult(state, "interrupted", node)
            skip_interrupt = False
            state = {**state, **self.nodes[node](state)}
            node = self._next(node, state)
            self.checkpoints[thread_id] = Checkpoint(deepcopy(state), node)
        raise RecursionLimit(f"exceeded {limit} steps")


def build_reply_graph(outbox: list[str]) -> Graph:
    def draft(s: State) -> State:
        return {
            "draft": f"Dear {s['customer']}, "
            + ("we're sorry. " * s.get("revisions", 0))
            + "Thanks."
        }

    def check(s: State) -> State:
        return {"ok": "sorry" in s["draft"] or s.get("revisions", 0) >= 2}

    def revise(s: State) -> State:
        return {"revisions": s.get("revisions", 0) + 1}

    def send(s: State) -> State:
        outbox.append(s["draft"])
        return {"sent": True}

    g = Graph(interrupt_before={"send"})
    g.add_node("draft", draft).add_node("check", check).add_node("revise", revise).add_node(
        "send", send
    )
    g.add_edge("draft", "check").add_edge("revise", "draft").add_edge("send", END)
    g.add_conditional_edge("check", lambda s: "send" if s["ok"] else "revise")
    return g
