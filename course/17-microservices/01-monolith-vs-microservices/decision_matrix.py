"""Weighted decision matrix: monolith, modular monolith or microservices."""

from __future__ import annotations

from dataclasses import dataclass

OPTIONS = ("monolith", "modular_monolith", "microservices")

# How well each option serves a driver when that driver is strong (0-5).
FIT: dict[str, dict[str, int]] = {
    "team_autonomy": {"monolith": 1, "modular_monolith": 3, "microservices": 5},
    "scaling_divergence": {"monolith": 1, "modular_monolith": 2, "microservices": 5},
    "simplicity": {"monolith": 5, "modular_monolith": 4, "microservices": 1},
    "low_ops_maturity": {"monolith": 5, "modular_monolith": 4, "microservices": 0},
    "latency_sensitivity": {"monolith": 5, "modular_monolith": 5, "microservices": 2},
    "change_isolation": {"monolith": 1, "modular_monolith": 4, "microservices": 5},
}


@dataclass(frozen=True)
class Result:
    choice: str
    scores: dict[str, float]
    top_drivers: list[str]


def decide(weights: dict[str, float]) -> Result:
    unknown = set(weights) - set(FIT)
    if unknown:
        raise KeyError(f"unknown drivers: {sorted(unknown)}")
    scores = {o: sum(w * FIT[d][o] for d, w in weights.items()) for o in OPTIONS}
    choice = max(
        OPTIONS, key=lambda o: (scores[o], -OPTIONS.index(o))
    )  # ties go to the simpler option
    runner_up = max((o for o in OPTIONS if o != choice), key=lambda o: scores[o])
    margin = {d: w * (FIT[d][choice] - FIT[d][runner_up]) for d, w in weights.items()}
    top = sorted((d for d in margin if margin[d] > 0), key=lambda d: -margin[d])[:3]
    return Result(choice, scores, top)


SCENARIOS: dict[str, dict[str, float]] = {
    "startup-3-devs": {
        "simplicity": 3,
        "low_ops_maturity": 3,
        "team_autonomy": 0.5,
        "change_isolation": 1,
    },
    "scale-up-6-teams-gpu": {
        "team_autonomy": 3,
        "scaling_divergence": 3,
        "change_isolation": 2,
        "simplicity": 1,
    },
}

if __name__ == "__main__":
    for name, w in SCENARIOS.items():
        r = decide(w)
        print(name, r.choice, r.top_drivers)
