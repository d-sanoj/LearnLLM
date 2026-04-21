"""Multi-hop retrieval, routing and a toy knowledge graph."""

from __future__ import annotations

import re
from collections import deque

FACTS = [
    "The billing service is owned by the Payments team.",
    "The search service is owned by the Discovery team.",
    "The Payments team is managed by Priya Shah.",
    "The Discovery team is managed by Tom Okafor.",
    "Priya Shah joined the company in 2019.",
]

STOP = {"the", "is", "by", "who", "a", "of", "that", "which", "what", "team", "service", "does"}


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def retrieve(query: str, k: int = 1) -> list[str]:
    q = words(query)
    return sorted(FACTS, key=lambda f: (-len(q & words(f)), FACTS.index(f)))[:k]


def bridge_entity(fact: str) -> str | None:
    m = re.search(r"owned by the (\w+) team", fact)
    return m.group(1) if m else None


def two_hop(question: str) -> tuple[str | None, list[str]]:
    first = retrieve(question)[0]
    team = bridge_entity(first)
    if team is None:
        return None, [first]
    second = retrieve(f"{team} team managed")[0]
    m = re.search(r"managed by ([A-Z]\w+ [A-Z]\w+)", second)
    return (m.group(1) if m else None), [first, second]


def route(question: str) -> str:
    q = question.lower()
    if re.search(r"\border\b|\btracking\b|\bdelivery\b", q):
        return "orders_api"
    if any(w in q for w in ("leave", "expense", "policy", "holiday")):
        return "hr_index"
    return "engineering_index"


EDGES = [
    ("billing service", "owned_by", "Payments team"),
    ("search service", "owned_by", "Discovery team"),
    ("Payments team", "managed_by", "Priya Shah"),
    ("Discovery team", "managed_by", "Tom Okafor"),
]


def graph_path(start: str, goal_relation: str) -> list[tuple[str, str, str]]:
    """Breadth-first search for the first edge with `goal_relation` reachable from `start`."""
    adj: dict[str, list[tuple[str, str, str]]] = {}
    for e in EDGES:
        adj.setdefault(e[0], []).append(e)
    queue: deque[tuple[str, list[tuple[str, str, str]]]] = deque([(start, [])])
    seen = {start}
    while queue:
        node, path = queue.popleft()
        for edge in adj.get(node, []):
            if edge[1] == goal_relation:
                return [*path, edge]
            if edge[2] not in seen:
                seen.add(edge[2])
                queue.append((edge[2], [*path, edge]))
    return []
