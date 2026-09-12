"""Capacity and cost model behind design_doc.md."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Assumptions:
    employees: int = 30_000
    daily_active_share: float = 0.40
    questions_per_active_user: float = 6
    business_hours: float = 8
    peak_factor: float = 3.0
    cache_hit_rate: float = 0.25
    seconds_per_generation: float = 7.0
    input_tokens: int = 2_500
    output_tokens: int = 300
    price_in_per_m: float = 0.40  # illustrative, not a quote
    price_out_per_m: float = 1.60
    replica_tps: float = 1_500
    headroom: float = 0.3
    chunks: int = 2_000_000
    dims: int = 768
    index_overhead: float = 0.5


DEFAULT = Assumptions()


def model(a: Assumptions = DEFAULT) -> dict[str, float]:
    per_day = a.employees * a.daily_active_share * a.questions_per_active_user
    peak_qps = per_day / (a.business_hours * 3600) * a.peak_factor
    model_qps = peak_qps * (1 - a.cache_hit_rate)
    concurrency = model_qps * a.seconds_per_generation
    peak_out_tps = model_qps * a.output_tokens
    model_calls_per_day = per_day * (1 - a.cache_hit_rate)
    cost_per_call = (a.input_tokens * a.price_in_per_m + a.output_tokens * a.price_out_per_m) / 1e6
    api_month = model_calls_per_day * cost_per_call * 30
    replicas = max(1, math.ceil(peak_out_tps / a.replica_tps * (1 + a.headroom)))
    index_gb = a.chunks * a.dims * 4 * (1 + a.index_overhead) / 1e9
    return {
        "questions_per_day": per_day,
        "peak_qps": round(peak_qps, 2),
        "model_qps": round(model_qps, 2),
        "concurrency": round(concurrency, 1),
        "peak_output_tps": round(peak_out_tps),
        "api_cost_month": round(api_month),
        "cost_per_question": round(api_month / (per_day * 30), 4),
        "replicas": replicas,
        "index_gb": round(index_gb, 1),
    }


if __name__ == "__main__":
    for k, v in model().items():
        print(f"{k:20} {v}")
