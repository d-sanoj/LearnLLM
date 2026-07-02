"""Classifier-free guidance on a two-class Gaussian mixture with exact noise predictors."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

F = NDArray[np.float64]
MEANS = (-2.0, 2.0)
S = 0.7
WEIGHTS = (0.5, 0.5)


def alpha_bar(T: int = 1000) -> F:
    return np.cumprod(1 - np.linspace(1e-4, 0.02, T)).astype(np.float64)


def eps_component(x: F, ab: float, mu: float) -> F:
    var = ab * S**2 + (1 - ab)
    return np.sqrt(1 - ab) * (x - np.sqrt(ab) * mu) / var


def eps_conditional(x: F, ab: float, c: int) -> F:
    return eps_component(x, ab, MEANS[c])


def eps_unconditional(x: F, ab: float) -> F:
    var = ab * S**2 + (1 - ab)
    logp = np.stack(
        [
            np.log(w) - (x - np.sqrt(ab) * m) ** 2 / (2 * var)
            for w, m in zip(WEIGHTS, MEANS, strict=True)
        ]
    )
    resp = np.exp(logp - logp.max(0))
    resp /= resp.sum(0)
    return sum(r * eps_component(x, ab, m) for r, m in zip(resp, MEANS, strict=True))  # type: ignore[return-value]


def guided_sample(n: int, c: int, w: float, steps: int = 50, seed: int = 0) -> F:
    ab_all = alpha_bar()
    ts = np.linspace(len(ab_all) - 1, 0, steps).round().astype(int)
    x = np.random.default_rng(seed).standard_normal(n)
    for i, t in enumerate(ts):
        ab = ab_all[t]
        ab_prev = ab_all[ts[i + 1]] if i + 1 < len(ts) else 1.0
        eu = eps_unconditional(x, ab)
        eps = eu + w * (eps_conditional(x, ab, c) - eu)
        x0 = (x - np.sqrt(1 - ab) * eps) / np.sqrt(ab)
        x = np.sqrt(ab_prev) * x0 + np.sqrt(1 - ab_prev) * eps
    return x


def sweep(
    ws: tuple[float, ...] = (0.0, 1.0, 3.0, 7.5), c: int = 1, n: int = 5000
) -> list[dict[str, float]]:
    rows = []
    for w in ws:
        x = guided_sample(n, c, w)
        on_side = x > 0 if c == 1 else x < 0
        rows.append(
            {"w": w, "accuracy": float(on_side.mean()), "diversity": float(x[on_side].std())}
        )
    return rows


if __name__ == "__main__":
    for row in sweep():
        print(row)
