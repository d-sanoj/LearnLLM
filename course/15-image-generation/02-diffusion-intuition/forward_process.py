"""The diffusion forward process: schedules, closed-form noising and SNR."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import NDArray

F = NDArray[np.float64]


def linear_betas(T: int = 1000, start: float = 1e-4, end: float = 0.02) -> F:
    return np.linspace(start, end, T)


def cosine_betas(T: int = 1000, s: float = 0.008) -> F:
    steps = np.arange(T + 1) / T
    f = np.cos((steps + s) / (1 + s) * math.pi / 2) ** 2
    alpha_bar = f / f[0]
    return np.clip(1 - alpha_bar[1:] / alpha_bar[:-1], 0, 0.999)


def alpha_bar(betas: F) -> F:
    return np.cumprod(1 - betas).astype(np.float64)


def q_sample(x0: F, t: int, betas: F, rng: np.random.Generator) -> F:
    """Sample x_t directly from x_0 (t is 0-based: t=0 means one noising step)."""
    ab = alpha_bar(betas)[t]
    return math.sqrt(ab) * x0 + math.sqrt(1 - ab) * rng.standard_normal(x0.shape)


def q_step(x_prev: F, t: int, betas: F, rng: np.random.Generator) -> F:
    return math.sqrt(1 - betas[t]) * x_prev + math.sqrt(betas[t]) * rng.standard_normal(
        x_prev.shape
    )


def snr(betas: F) -> F:
    ab = alpha_bar(betas)
    return ab / (1 - ab)


def digits() -> F:
    from sklearn.datasets import load_digits

    x = load_digits().images.astype(np.float64)
    return x / 8.0 - 1.0  # scale 0..16 to -1..1
