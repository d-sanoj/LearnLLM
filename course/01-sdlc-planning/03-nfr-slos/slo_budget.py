"""Error-budget and latency-SLO calculations."""

from __future__ import annotations

import math


def allowed_downtime_minutes(slo: float, window_days: float) -> float:
    """Minutes of unavailability an availability SLO (e.g. 0.999) permits."""
    if not 0 < slo <= 1:
        raise ValueError("slo must be in (0, 1]")
    return (1 - slo) * window_days * 24 * 60


def budget_consumed(slo: float, window_days: float, downtime_minutes: float) -> float:
    allowed = allowed_downtime_minutes(slo, window_days)
    if allowed == 0:
        return math.inf if downtime_minutes > 0 else 0.0
    return downtime_minutes / allowed


def burn_rate(slo: float, bad_fraction_now: float) -> float:
    """How fast budget burns: 1.0 spends it exactly over the window."""
    allowed = 1 - slo
    return (
        math.inf
        if allowed == 0 and bad_fraction_now > 0
        else bad_fraction_now / allowed
        if allowed
        else 0.0
    )


def percentile(samples: list[float], q: float) -> float:
    """Nearest-rank percentile, q in (0, 100]."""
    if not samples:
        raise ValueError("no samples")
    if not 0 < q <= 100:
        raise ValueError("q must be in (0, 100]")
    ordered = sorted(samples)
    rank = math.ceil(q / 100 * len(ordered))
    return ordered[rank - 1]


def latency_slo_met(samples: list[float], q: float, target_seconds: float) -> bool:
    return percentile(samples, q) <= target_seconds


if __name__ == "__main__":
    print(f"99.9% over 30 days allows {allowed_downtime_minutes(0.999, 30):.1f} minutes")
