"""Load balancing algorithms and a small simulation."""

from __future__ import annotations

import bisect
import hashlib
import itertools
import random


class RoundRobin:
    def __init__(self, nodes: list[str]) -> None:
        self._it = itertools.cycle(nodes)

    def pick(self, load: dict[str, int], key: str = "") -> str:
        return next(self._it)


class LeastConnections:
    def __init__(self, nodes: list[str]) -> None:
        self.nodes = nodes

    def pick(self, load: dict[str, int], key: str = "") -> str:
        return min(self.nodes, key=lambda n: (load[n], n))


class PowerOfTwo:
    def __init__(self, nodes: list[str], seed: int = 0) -> None:
        self.nodes, self.rng = nodes, random.Random(seed)

    def pick(self, load: dict[str, int], key: str = "") -> str:
        a, b = self.rng.sample(self.nodes, 2)
        return a if load[a] <= load[b] else b


def _h(value: str) -> int:
    return int.from_bytes(hashlib.sha256(value.encode()).digest()[:8], "big")


class HashRing:
    def __init__(self, nodes: list[str], vnodes: int = 100) -> None:
        self.vnodes = vnodes
        self.ring: list[tuple[int, str]] = []
        for n in nodes:
            self.add(n)

    def add(self, node: str) -> None:
        for i in range(self.vnodes):
            bisect.insort(self.ring, (_h(f"{node}#{i}"), node))

    def remove(self, node: str) -> None:
        self.ring = [(h, n) for h, n in self.ring if n != node]

    def node_for(self, key: str) -> str:
        idx = bisect.bisect(self.ring, (_h(key), "")) % len(self.ring)
        return self.ring[idx][1]

    def pick(self, load: dict[str, int], key: str = "") -> str:
        return self.node_for(key)


def simulate(
    balancer: RoundRobin | LeastConnections | PowerOfTwo,
    nodes: list[str],
    steps: int = 2000,
    seed: int = 1,
) -> dict[str, float]:
    """One arrival per tick; durations heavy-tailed (Pareto). Returns peak and mean in-flight per node."""
    rng = random.Random(seed)
    load = dict.fromkeys(nodes, 0)
    finishing: list[tuple[int, str]] = []
    peak, total = 0, 0
    for t in range(steps):
        while finishing and finishing[0][0] <= t:
            _, n = finishing.pop(0)
            load[n] -= 1
        n = balancer.pick(load)
        load[n] += 1
        duration = int(min(rng.paretovariate(1.5) * 2, 200))
        bisect.insort(finishing, (t + duration, n))
        peak = max(peak, max(load.values()))
        total += max(load.values())
    return {"peak": peak, "mean_max": total / steps}
