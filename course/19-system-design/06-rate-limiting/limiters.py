"""Token bucket, leaky bucket and sliding-window limiters with per-tenant state."""

from __future__ import annotations

import time
from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass, field

Clock = Callable[[], float]


@dataclass
class TokenBucket:
    capacity: float
    refill_per_s: float
    clock: Clock = time.monotonic
    state: dict[str, tuple[float, float]] = field(default_factory=dict)  # tenant -> (tokens, last)

    def _level(self, tenant: str) -> float:
        tokens, last = self.state.get(tenant, (self.capacity, self.clock()))
        now = self.clock()
        tokens = min(self.capacity, tokens + (now - last) * self.refill_per_s)
        self.state[tenant] = (tokens, now)
        return tokens

    def allow(self, tenant: str, cost: float = 1.0) -> bool:
        tokens = self._level(tenant)
        if tokens < cost:
            return False
        self.state[tenant] = (tokens - cost, self.clock())
        return True

    def refund(self, tenant: str, amount: float) -> None:
        tokens = self._level(tenant)
        self.state[tenant] = (min(self.capacity, tokens + amount), self.clock())

    def retry_after(self, tenant: str, cost: float = 1.0) -> float:
        return max(0.0, (cost - self._level(tenant)) / self.refill_per_s)


@dataclass
class LeakyBucket:
    """Queue-style: admits a request if the queue (drained at a fixed rate) has room."""

    size: int
    leak_per_s: float
    clock: Clock = time.monotonic
    state: dict[str, tuple[float, float]] = field(default_factory=dict)  # tenant -> (level, last)

    def allow(self, tenant: str) -> bool:
        level, last = self.state.get(tenant, (0.0, self.clock()))
        now = self.clock()
        level = max(0.0, level - (now - last) * self.leak_per_s)
        if level + 1 > self.size:
            self.state[tenant] = (level, now)
            return False
        self.state[tenant] = (level + 1, now)
        return True


@dataclass
class SlidingWindowLog:
    limit: int
    window_s: float
    clock: Clock = time.monotonic
    log: dict[str, deque[float]] = field(default_factory=lambda: defaultdict(deque))

    def allow(self, tenant: str) -> bool:
        now = self.clock()
        q = self.log[tenant]
        while q and q[0] <= now - self.window_s:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True
