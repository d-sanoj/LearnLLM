"""Capacity and cost model for LLM serving."""

from __future__ import annotations

import math


def concurrency(arrival_rps: float, seconds_in_system: float) -> float:
    """Little's Law: L = lambda * W."""
    return arrival_rps * seconds_in_system


def request_seconds(ttft_s: float, output_tokens: int, decode_tps: float) -> float:
    return ttft_s + output_tokens / decode_tps


def replicas_needed(peak_output_tps: float, per_replica_tps: float, headroom: float = 0.3) -> int:
    return max(1, math.ceil(peak_output_tps / per_replica_tps * (1 + headroom)))


def api_cost_per_month(
    requests_per_day: float,
    in_tokens: int,
    out_tokens: int,
    price_in_per_m: float,
    price_out_per_m: float,
    cached_share: float = 0.0,
    cached_price_per_m: float | None = None,
) -> float:
    cached_price = price_in_per_m if cached_price_per_m is None else cached_price_per_m
    per_request = (
        in_tokens * (1 - cached_share) * price_in_per_m
        + in_tokens * cached_share * cached_price
        + out_tokens * price_out_per_m
    ) / 1e6
    return round(per_request * requests_per_day * 30, 2)


def self_hosted_cost_per_m_tokens(
    gpu_hour_price: float, replica_tps: float, utilisation: float
) -> float:
    tokens_per_hour = replica_tps * 3600 * utilisation
    return round(gpu_hour_price / tokens_per_hour * 1e6, 3)


def break_even_tokens_per_month(
    gpu_hour_price: float, replicas: int, api_price_per_m: float
) -> float:
    """Monthly token volume above which always-on self-hosting is cheaper than the API."""
    monthly_fixed = gpu_hour_price * 24 * 30 * replicas
    return monthly_fixed / api_price_per_m * 1e6
