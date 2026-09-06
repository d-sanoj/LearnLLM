"""LRU+TTL cache, cache-aside and write-through, and a hit-rate simulation."""

from __future__ import annotations

import time
from collections import OrderedDict
from collections.abc import Callable
from typing import Any

import numpy as np


class LRUCache:
    def __init__(
        self, capacity: int, ttl: float | None = None, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self.capacity, self.ttl, self.clock = capacity, ttl, clock
        self.data: OrderedDict[str, tuple[Any, float]] = OrderedDict()
        self.hits = self.misses = 0

    def get(self, key: str) -> Any | None:
        item = self.data.get(key)
        if item is None or (self.ttl is not None and self.clock() - item[1] > self.ttl):
            self.data.pop(key, None)
            self.misses += 1
            return None
        self.data.move_to_end(key)
        self.hits += 1
        return item[0]

    def set(self, key: str, value: Any) -> None:
        self.data[key] = (value, self.clock())
        self.data.move_to_end(key)
        while len(self.data) > self.capacity:
            self.data.popitem(last=False)

    def delete(self, key: str) -> None:
        self.data.pop(key, None)

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total else 0.0


class SlowStore:
    def __init__(self) -> None:
        self.rows: dict[str, Any] = {}
        self.reads = 0

    def read(self, key: str) -> Any:
        self.reads += 1
        return self.rows.get(key)

    def write(self, key: str, value: Any) -> None:
        self.rows[key] = value


class CacheAside:
    def __init__(self, cache: LRUCache, store: SlowStore) -> None:
        self.cache, self.store = cache, store

    def get(self, key: str) -> Any:
        value = self.cache.get(key)
        if value is None:
            value = self.store.read(key)
            if value is not None:
                self.cache.set(key, value)
        return value

    def put(self, key: str, value: Any) -> None:
        self.store.write(key, value)
        self.cache.delete(key)  # invalidate, don't update: avoids racing writers leaving stale data


class WriteThrough(CacheAside):
    def put(self, key: str, value: Any) -> None:
        self.store.write(key, value)
        self.cache.set(key, value)


def zipf_hit_rate(
    capacity: int, n_items: int = 10_000, requests: int = 50_000, skew: float = 1.1, seed: int = 0
) -> float:
    rng = np.random.default_rng(seed)
    ranks = np.arange(1, n_items + 1)
    probs = ranks ** (-skew)
    probs /= probs.sum()
    cache = LRUCache(capacity)
    for item in rng.choice(n_items, size=requests, p=probs):
        key = str(item)
        if cache.get(key) is None:
            cache.set(key, True)
    return cache.hit_rate
