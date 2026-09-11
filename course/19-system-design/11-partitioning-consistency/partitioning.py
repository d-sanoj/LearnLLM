"""Partitioners, a replicated store with lag, quorums and tenant-scoped vector indexes."""

from __future__ import annotations

import bisect
import hashlib
from collections import Counter
from dataclasses import dataclass, field

import numpy as np


def _h(key: str) -> int:
    return int.from_bytes(hashlib.md5(key.encode(), usedforsecurity=False).digest()[:8], "big")


def hash_partition(key: str, n: int) -> int:
    return _h(key) % n


def range_partition(key: str, boundaries: list[str]) -> int:
    """boundaries=['g', 'n', 't'] -> shards [..g), [g..n), [n..t), [t..)."""
    return bisect.bisect_right(boundaries, key)


def skew(assignments: list[int], n: int) -> float:
    counts = Counter(assignments)
    mean = len(assignments) / n
    return max(counts.get(i, 0) for i in range(n)) / mean


@dataclass
class Directory:
    shards: int
    table: dict[str, int] = field(default_factory=dict)

    def shard_for(self, tenant: str) -> int:
        return self.table.setdefault(tenant, hash_partition(tenant, self.shards))

    def move(self, tenant: str, shard: int) -> None:
        self.table[tenant] = shard


@dataclass
class ReplicatedStore:
    n: int = 3
    lag_ticks: int = 2
    replicas: list[dict[str, tuple[int, str]]] = field(
        default_factory=list
    )  # key -> (version, value)
    pending: list[tuple[int, int, str, int, str]] = field(
        default_factory=list
    )  # (apply_at, replica, key, ver, val)
    tick: int = 0
    version: int = 0

    def __post_init__(self) -> None:
        self.replicas = [{} for _ in range(self.n)]

    def write(self, key: str, value: str, w: int = 1) -> None:
        self.version += 1
        for i in range(self.n):
            if i < w:
                self.replicas[i][key] = (self.version, value)  # synchronous acks
            else:
                self.pending.append((self.tick + self.lag_ticks, i, key, self.version, value))

    def advance(self, ticks: int = 1) -> None:
        self.tick += ticks
        due = [p for p in self.pending if p[0] <= self.tick]
        self.pending = [p for p in self.pending if p[0] > self.tick]
        for _, i, key, ver, val in due:
            if self.replicas[i].get(key, (0, ""))[0] < ver:
                self.replicas[i][key] = (ver, val)

    def read(self, key: str, replica: int) -> str | None:
        item = self.replicas[replica].get(key)
        return item[1] if item else None

    def quorum_read(self, key: str, r: int) -> str | None:
        """Read from the last r replicas (worst case for freshness) and return the newest version."""
        items = [self.replicas[i].get(key) for i in range(self.n - r, self.n)]
        found = [it for it in items if it]
        return max(found)[1] if found else None


class TenantVectorIndex:
    """One namespace per tenant; queries without a tenant are refused."""

    def __init__(self) -> None:
        self.spaces: dict[str, list[tuple[str, np.ndarray]]] = {}

    def add(self, tenant: str, doc_id: str, vec: np.ndarray) -> None:
        self.spaces.setdefault(tenant, []).append((doc_id, vec / np.linalg.norm(vec)))

    def search(self, tenant: str | None, vec: np.ndarray, k: int = 3) -> list[str]:
        if not tenant:
            raise PermissionError("tenant is required for vector search")
        space = self.spaces.get(tenant, [])
        q = vec / np.linalg.norm(vec)
        scored = sorted(space, key=lambda item: -float(item[1] @ q))
        return [doc for doc, _ in scored[:k]]
