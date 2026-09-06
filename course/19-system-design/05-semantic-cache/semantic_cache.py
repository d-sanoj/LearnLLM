"""A semantic cache for LLM answers with scope keys, threshold, TTL and no-cache rules."""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

Vec = NDArray[np.float64]
NO_CACHE = re.compile(r"\b(today|now|my balance|my order|current|latest)\b", re.I)


@dataclass
class Entry:
    vector: Vec
    query: str
    answer: str
    created: float


@dataclass
class SemanticCache:
    embed: Callable[[str], Vec]
    threshold: float = 0.9
    ttl: float = 24 * 3600
    clock: Callable[[], float] = time.time
    entries: dict[tuple[str, ...], list[Entry]] = field(default_factory=dict)
    stats: dict[str, int] = field(default_factory=lambda: {"hits": 0, "misses": 0, "skipped": 0})

    @staticmethod
    def cacheable(query: str, used_tools: bool = False) -> bool:
        return not used_tools and not NO_CACHE.search(query)

    def _unit(self, text: str) -> Vec:
        v = np.asarray(self.embed(text), dtype=np.float64)
        n = np.linalg.norm(v)
        return v / n if n else v

    def lookup(self, query: str, scope: tuple[str, ...]) -> tuple[str, float] | None:
        if not self.cacheable(query):
            self.stats["skipped"] += 1
            return None
        now = self.clock()
        live = [e for e in self.entries.get(scope, []) if now - e.created <= self.ttl]
        self.entries[scope] = live
        if live:
            q = self._unit(query)
            sims = np.array([float(q @ e.vector) for e in live])
            best = int(sims.argmax())
            if sims[best] >= self.threshold:
                self.stats["hits"] += 1
                return live[best].answer, float(sims[best])
        self.stats["misses"] += 1
        return None

    def store(
        self, query: str, answer: str, scope: tuple[str, ...], used_tools: bool = False
    ) -> bool:
        if not self.cacheable(query, used_tools):
            return False
        self.entries.setdefault(scope, []).append(
            Entry(self._unit(query), query, answer, self.clock())
        )
        return True

    def invalidate(self, scope: tuple[str, ...]) -> None:
        self.entries.pop(scope, None)


class BagOfWords:
    """Deterministic toy embedder for tests: hashed word counts with light normalisation."""

    STOP = {"how", "do", "i", "can", "my", "the", "a", "to", "is", "what"}

    def __init__(self, dim: int = 512) -> None:
        self.dim = dim

    def __call__(self, text: str) -> Vec:
        v = np.zeros(self.dim)
        for w in re.findall(r"[a-z0-9]+", text.lower()):
            if w not in self.STOP:
                v[sum(map(ord, w.rstrip("s"))) % self.dim] += 1.0
        return v
