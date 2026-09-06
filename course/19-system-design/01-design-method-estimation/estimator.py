"""Back-of-the-envelope estimates for an AI service."""

from __future__ import annotations

from dataclasses import dataclass

SECONDS_PER_DAY = 86_400
LATENCY_MS = {
    "memory_ref": 0.0001,
    "ssd_random_read": 0.1,
    "dc_round_trip": 0.5,
    "redis_get": 1.0,
    "postgres_indexed_query": 3.0,
    "vector_search_1m": 10.0,
    "cross_continent_round_trip": 150.0,
}


@dataclass(frozen=True)
class Requirements:
    daily_active_users: int
    requests_per_user_per_day: float
    input_tokens: int
    output_tokens: int
    peak_factor: float = 3.0
    bytes_stored_per_request: int = 4_000
    retention_days: int = 365
    replication: int = 3


def estimate(r: Requirements) -> dict[str, float]:
    per_day = r.daily_active_users * r.requests_per_user_per_day
    avg_rps = per_day / SECONDS_PER_DAY
    peak_rps = avg_rps * r.peak_factor
    return {
        "requests_per_day": per_day,
        "avg_rps": round(avg_rps, 2),
        "peak_rps": round(peak_rps, 2),
        "peak_input_tps": round(peak_rps * r.input_tokens),
        "peak_output_tps": round(peak_rps * r.output_tokens),
        "tokens_per_day_millions": round(per_day * (r.input_tokens + r.output_tokens) / 1e6, 1),
        "storage_gb": round(
            per_day * r.bytes_stored_per_request * r.retention_days * r.replication / 1e9, 1
        ),
    }


def latency_budget(path: list[tuple[str, float]], target_ms: float) -> dict[str, float]:
    """Sum component latencies (name, ms; use LATENCY_MS keys or explicit values) and report headroom."""
    total = sum(ms for _, ms in path)
    return {
        "total_ms": round(total, 2),
        "headroom_ms": round(target_ms - total, 2),
        "fits": float(total <= target_ms),
    }


EXAMPLE = Requirements(
    daily_active_users=50_000, requests_per_user_per_day=8, input_tokens=1_500, output_tokens=300
)
