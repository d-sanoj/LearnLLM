"""Recommend data stores per workload and keep the operational footprint small."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Workload:
    name: str
    kind: str  # "transactional", "vector_search", "events", "cache", "blobs", "analytics"
    size: int = 0  # rows/vectors/objects
    needs_joins_with_relational: bool = False


DEDICATED_VECTOR_THRESHOLD = 5_000_000


def recommend(w: Workload, existing: set[str]) -> tuple[str, str]:
    if w.kind == "transactional":
        return "postgresql", "relational integrity and transactions"
    if w.kind == "vector_search":
        if "postgresql" in existing and (
            w.size < DEDICATED_VECTOR_THRESHOLD or w.needs_joins_with_relational
        ):
            return (
                "postgresql+pgvector",
                "reuse PostgreSQL: one backup and access model, joins with metadata",
            )
        return "vector_db", "large index or advanced vector features justify a dedicated store"
    if w.kind in {"events", "cache"}:
        return "redis", "streams and caching from one lightweight store"
    if w.kind == "blobs":
        return "object_storage", "cheap durable storage for files"
    if w.kind == "analytics":
        return "columnar_warehouse", "keep scans off the OLTP database"
    raise ValueError(f"unknown workload kind {w.kind!r}")


def plan(workloads: list[Workload]) -> dict[str, object]:
    existing: set[str] = set()
    choices: dict[str, str] = {}
    for w in sorted(workloads, key=lambda w: w.kind != "transactional"):  # relational first
        store, _ = recommend(w, existing)
        choices[w.name] = store
        existing.add(store.split("+")[0])
    systems = {s.split("+")[0] for s in choices.values()}
    return {"choices": choices, "systems": sorted(systems), "footprint": len(systems)}


def warnings(proposed: dict[str, str], workloads: list[Workload]) -> list[str]:
    out = []
    by_name = {w.name: w for w in workloads}
    for name, store in proposed.items():
        w = by_name[name]
        if (
            store == "vector_db"
            and "postgresql" in proposed.values()
            and w.size < DEDICATED_VECTOR_THRESHOLD
        ):
            out.append(
                f"{name}: {w.size} vectors fit in pgvector; a dedicated vector DB adds a system to run"
            )
        if w.kind == "analytics" and store == "postgresql":
            out.append(f"{name}: analytics on the OLTP database will compete with product traffic")
    return out


PLATFORM = [
    Workload("tickets", "transactional", 2_000_000),
    Workload("article_embeddings", "vector_search", 50_000, needs_joins_with_relational=True),
    Workload("domain_events", "events"),
    Workload("rate_limits", "cache"),
    Workload("attachments", "blobs", 300_000),
    Workload("weekly_reports", "analytics"),
]
