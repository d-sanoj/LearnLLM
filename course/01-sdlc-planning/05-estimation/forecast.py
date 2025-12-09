"""Delivery forecasting: planning poker helpers and a Monte Carlo simulation."""

from __future__ import annotations

import math
import random

FIBONACCI = (1, 2, 3, 5, 8, 13, 21)


def poker_consensus(votes: list[int]) -> bool:
    """True when all votes sit within one Fibonacci step of each other."""
    if not votes or any(v not in FIBONACCI for v in votes):
        raise ValueError("votes must be Fibonacci card values")
    idx = [FIBONACCI.index(v) for v in votes]
    return max(idx) - min(idx) <= 1


def to_tshirt(points: int) -> str:
    for limit, size in ((2, "S"), (5, "M"), (8, "L")):
        if points <= limit:
            return size
    return "XL"


def simulate_weeks(
    throughput: list[int], backlog: int, trials: int = 5000, seed: int = 42
) -> list[int]:
    """Weeks needed to finish ``backlog`` stories, sampled from historical weekly throughput."""
    if not throughput or max(throughput) <= 0:
        raise ValueError("need positive historical throughput")
    rng = random.Random(seed)
    results = []
    for _ in range(trials):
        done = weeks = 0
        while done < backlog:
            done += rng.choice(throughput)
            weeks += 1
        results.append(weeks)
    return sorted(results)


def percentile_weeks(results: list[int], q: float) -> int:
    rank = math.ceil(q / 100 * len(results))
    return results[max(rank, 1) - 1]


if __name__ == "__main__":
    sims = simulate_weeks([3, 5, 2, 4, 6], backlog=40)
    print("50%:", percentile_weeks(sims, 50), "85%:", percentile_weeks(sims, 85))
