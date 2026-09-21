"""Canary, blue/green, shadow routing, feature flags and canary analysis."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np


def bucket(key: str) -> float:
    """Stable value in [0, 100) for sticky routing."""
    return int(hashlib.sha256(key.encode()).hexdigest()[:8], 16) % 10_000 / 100


@dataclass
class Router:
    stable: str
    canary: str | None = None
    canary_percent: float = 0.0
    shadow: str | None = None

    def route(self, user: str) -> str:
        if self.canary and bucket(user) < self.canary_percent:
            return self.canary
        return self.stable

    def mirror(self, user: str) -> str | None:
        return self.shadow  # receives a copy; its response is discarded

    def switch(self, new_version: str) -> str:
        """Blue/green: everything to the new version at once; returns the old one for instant rollback."""
        old, self.stable = self.stable, new_version
        self.canary, self.canary_percent = None, 0.0
        return old


@dataclass
class Flags:
    rules: dict[str, dict[str, object]] = field(default_factory=dict)

    def set(
        self,
        name: str,
        percent: float = 0.0,
        tenants_on: set[str] | None = None,
        tenants_off: set[str] | None = None,
    ) -> None:
        self.rules[name] = {
            "percent": percent,
            "on": tenants_on or set(),
            "off": tenants_off or set(),
        }

    def enabled(self, name: str, tenant: str, user: str) -> bool:
        rule = self.rules.get(name)
        if rule is None:
            return False
        off, on = rule["off"], rule["on"]
        assert isinstance(off, set) and isinstance(on, set)
        if tenant in off:
            return False
        if tenant in on:
            return True
        percent = rule["percent"]
        assert isinstance(percent, float | int)
        return bucket(f"{name}:{user}") < percent


def analyse(
    stable: dict[str, list[float]],
    canary: dict[str, list[float]],
    min_requests: int = 200,
    max_error_increase: float = 0.01,
    max_p95_ratio: float = 1.2,
) -> str:
    """Inputs: {'errors': [0/1...], 'latency': [seconds...]} per version."""
    if len(canary["errors"]) < min_requests:
        return "hold"
    err_s, err_c = float(np.mean(stable["errors"])), float(np.mean(canary["errors"]))
    p95_s, p95_c = (
        float(np.percentile(stable["latency"], 95)),
        float(np.percentile(canary["latency"], 95)),
    )
    if err_c - err_s > max_error_increase or p95_c > p95_s * max_p95_ratio:
        return "rollback"
    return "promote"


def simulate(n: int, error_rate: float, latency_scale: float, seed: int) -> dict[str, list[float]]:
    rng = np.random.default_rng(seed)
    return {
        "errors": list((rng.random(n) < error_rate).astype(float)),
        "latency": list(rng.gamma(2.0, latency_scale, n)),
    }


Handler = Callable[[str], str]
