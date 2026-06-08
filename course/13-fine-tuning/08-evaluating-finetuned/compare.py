"""Base vs tuned comparison with paired statistics and a pre-registered ship rule."""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass


@dataclass
class Paired:
    wins: int
    losses: int
    ties: int
    mean_delta: float


def paired(base: dict[str, float], tuned: dict[str, float], eps: float = 1e-9) -> Paired:
    deltas = [tuned[k] - base[k] for k in base]
    return Paired(
        wins=sum(d > eps for d in deltas),
        losses=sum(d < -eps for d in deltas),
        ties=sum(abs(d) <= eps for d in deltas),
        mean_delta=sum(deltas) / len(deltas),
    )


def sign_test(wins: int, losses: int) -> float:
    """Exact two-sided binomial test of wins vs losses under p = 0.5 (ties dropped)."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2**n
    return min(1.0, 2 * tail)


def probe_deltas(
    base: dict[str, float], tuned: dict[str, float], categories: dict[str, str]
) -> dict[str, float]:
    groups: dict[str, list[float]] = defaultdict(list)
    for case, cat in categories.items():
        groups[cat].append(tuned[case] - base[case])
    return {c: sum(v) / len(v) for c, v in sorted(groups.items())}


@dataclass
class Decision:
    ship: bool
    reasons: list[str]


def ship_decision(
    target: Paired,
    probes: dict[str, float],
    min_gain: float = 0.05,
    alpha: float = 0.05,
    max_probe_drop: float = 0.02,
) -> Decision:
    reasons = []
    if target.mean_delta < min_gain:
        reasons.append(f"target gain {target.mean_delta:.3f} below {min_gain}")
    p = sign_test(target.wins, target.losses)
    if p >= alpha:
        reasons.append(f"not significant (sign test p={p:.3f})")
    reasons += [f"probe '{c}' dropped {-d:.3f}" for c, d in probes.items() if d < -max_probe_drop]
    return Decision(not reasons, reasons)
