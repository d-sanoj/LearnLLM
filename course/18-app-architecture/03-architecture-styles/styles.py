"""Score architecture styles against quality-attribute drivers."""

from __future__ import annotations

from dataclasses import dataclass

STYLES = ("layered", "modular_monolith", "event_driven", "serverless", "microservices")
FIT: dict[str, dict[str, int]] = {  # 1 (poor) .. 5 (excellent)
    "simplicity": {
        "layered": 5,
        "modular_monolith": 4,
        "event_driven": 2,
        "serverless": 3,
        "microservices": 1,
    },
    "modifiability": {
        "layered": 2,
        "modular_monolith": 4,
        "event_driven": 4,
        "serverless": 3,
        "microservices": 4,
    },
    "independent_scaling": {
        "layered": 1,
        "modular_monolith": 2,
        "event_driven": 4,
        "serverless": 5,
        "microservices": 5,
    },
    "team_autonomy": {
        "layered": 1,
        "modular_monolith": 3,
        "event_driven": 3,
        "serverless": 3,
        "microservices": 5,
    },
    "spiky_load": {
        "layered": 2,
        "modular_monolith": 2,
        "event_driven": 4,
        "serverless": 5,
        "microservices": 3,
    },
    "low_ops_cost": {
        "layered": 5,
        "modular_monolith": 5,
        "event_driven": 2,
        "serverless": 4,
        "microservices": 1,
    },
    "debuggability": {
        "layered": 5,
        "modular_monolith": 4,
        "event_driven": 2,
        "serverless": 2,
        "microservices": 2,
    },
}


@dataclass(frozen=True)
class Context:
    weights: dict[str, float]
    long_gpu_jobs: bool = False
    strict_latency_ms: int | None = None


def disqualified(style: str, ctx: Context) -> str | None:
    if style == "serverless" and ctx.long_gpu_jobs:
        return "serverless functions are a poor fit for multi-minute GPU jobs"
    if style == "serverless" and ctx.strict_latency_ms is not None and ctx.strict_latency_ms < 200:
        return "cold starts break a sub-200 ms latency budget"
    return None


def rank(ctx: Context) -> list[tuple[str, float, str | None]]:
    rows = []
    for s in STYLES:
        score = sum(w * FIT[d][s] for d, w in ctx.weights.items())
        rows.append((s, round(score, 2), disqualified(s, ctx)))
    return sorted(rows, key=lambda r: (r[2] is None, r[1]), reverse=True)


def recommend(ctx: Context) -> str:
    return next(s for s, _, why in rank(ctx) if why is None)


SCENARIOS = {
    "internal-tool": Context(
        {"simplicity": 3, "low_ops_cost": 3, "debuggability": 2, "modifiability": 1}
    ),
    "ai-support-platform": Context(
        {
            "independent_scaling": 3,
            "team_autonomy": 2,
            "modifiability": 2,
            "spiky_load": 1,
            "simplicity": 0.5,
        },
        long_gpu_jobs=True,
    ),
    "webhook-processor": Context({"spiky_load": 3, "low_ops_cost": 2, "independent_scaling": 1}),
}
