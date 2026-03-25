"""Exact-match response cache for LLM calls with TTL, LRU eviction and stats."""

from __future__ import annotations

import hashlib
import json
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


def cache_key(model: str, messages: list[dict[str, str]], **params: Any) -> str:
    canonical = json.dumps(
        {"model": model, "messages": messages, "params": params},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode()).hexdigest()


@dataclass
class Stats:
    hits: int = 0
    misses: int = 0

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total else 0.0


class ResponseCache:
    def __init__(
        self,
        max_entries: int = 1000,
        ttl_s: float = 3600.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.max_entries, self.ttl_s, self.clock = max_entries, ttl_s, clock
        self._data: OrderedDict[str, tuple[float, str]] = OrderedDict()
        self.stats = Stats()

    def get(self, key: str) -> str | None:
        entry = self._data.get(key)
        if entry is None or self.clock() - entry[0] > self.ttl_s:
            self._data.pop(key, None)
            self.stats.misses += 1
            return None
        self._data.move_to_end(key)
        self.stats.hits += 1
        return entry[1]

    def put(self, key: str, value: str) -> None:
        self._data[key] = (self.clock(), value)
        self._data.move_to_end(key)
        while len(self._data) > self.max_entries:
            self._data.popitem(last=False)

    def __len__(self) -> int:
        return len(self._data)


def cached_complete(
    cache: ResponseCache,
    complete: Callable[..., str],
    model: str,
    messages: list[dict[str, str]],
    temperature: float = 0.0,
    allow_nondeterministic: bool = False,
    **params: Any,
) -> str:
    if temperature > 0 and not allow_nondeterministic:
        return complete(model=model, messages=messages, temperature=temperature, **params)
    key = cache_key(model, messages, temperature=temperature, **params)
    hit = cache.get(key)
    if hit is not None:
        return hit
    answer = complete(model=model, messages=messages, temperature=temperature, **params)
    cache.put(key, answer)
    return answer
