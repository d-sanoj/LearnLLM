"""DDPM vs DDIM sampling, using the exact noise predictor for Gaussian data."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

F = NDArray[np.float64]


class Schedule:
    def __init__(self, T: int = 1000) -> None:
        self.T = T
        self.betas = np.linspace(1e-4, 0.02, T)
        self.alphas = 1 - self.betas
        self.alpha_bar = np.cumprod(self.alphas)


def exact_eps(x: F, t: int, sched: Schedule, mu: float, s: float) -> F:
    """E[eps | x_t] when x0 ~ N(mu, s^2): the best possible noise predictor."""
    ab = sched.alpha_bar[t]
    var = ab * s**2 + (1 - ab)
    return np.sqrt(1 - ab) * (x - np.sqrt(ab) * mu) / var


def ddpm_sample(
    n: int, sched: Schedule, mu: float, s: float, seed: int, steps: int | None = None
) -> F:
    """Ancestral sampling; `steps` truncates the chain naively to show why DDPM needs all steps."""
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    ts = (
        np.linspace(sched.T - 1, 0, steps).round().astype(int)
        if steps
        else np.arange(sched.T)[::-1]
    )
    for t in ts:
        eps = exact_eps(x, t, sched, mu, s)
        a, ab, b = sched.alphas[t], sched.alpha_bar[t], sched.betas[t]
        x = (x - b / np.sqrt(1 - ab) * eps) / np.sqrt(a)
        if t > 0:
            x += np.sqrt(b) * rng.standard_normal(n)
    return x


def ddim_sample(
    n: int, sched: Schedule, mu: float, s: float, seed: int, steps: int = 50, eta: float = 0.0
) -> F:
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    ts = np.linspace(sched.T - 1, 0, steps).round().astype(int)
    for i, t in enumerate(ts):
        ab = sched.alpha_bar[t]
        ab_prev = sched.alpha_bar[ts[i + 1]] if i + 1 < len(ts) else 1.0
        eps = exact_eps(x, t, sched, mu, s)
        x0 = (x - np.sqrt(1 - ab) * eps) / np.sqrt(ab)
        sigma = eta * np.sqrt((1 - ab_prev) / (1 - ab) * (1 - ab / ab_prev))
        x = np.sqrt(ab_prev) * x0 + np.sqrt(max(1 - ab_prev - sigma**2, 0.0)) * eps
        if eta > 0 and i + 1 < len(ts):
            x += sigma * rng.standard_normal(n)
    return x


def moment_error(x: F, mu: float, s: float) -> float:
    return abs(float(x.mean()) - mu) + abs(float(x.std()) - s)
