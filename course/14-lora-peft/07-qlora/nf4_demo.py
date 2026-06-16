"""Simulate NF4 (4-bit NormalFloat) quantisation and compare with uniform int4."""

from __future__ import annotations

from statistics import NormalDist

import numpy as np
from numpy.typing import NDArray


def nf4_levels() -> NDArray[np.float32]:
    """16 levels: 8 positive and 7 negative normal quantiles plus an exact zero, scaled to [-1, 1]."""
    nd = NormalDist()
    offset = 0.9677  # as in the QLoRA reference implementation
    pos = [nd.inv_cdf(p) for p in np.linspace(offset, 0.5, 9)[:-1]]
    neg = [-nd.inv_cdf(p) for p in np.linspace(offset, 0.5, 8)[:-1]]
    levels = np.array(sorted([*neg, 0.0, *pos]), dtype=np.float64)
    return (levels / np.abs(levels).max()).astype(np.float32)


def quantize_to_levels(
    w: NDArray[np.float32], levels: NDArray[np.float32], block: int = 64
) -> NDArray[np.float32]:
    blocks = w.reshape(-1, block)
    scale = np.abs(blocks).max(axis=1, keepdims=True)
    normed = blocks / scale
    idx = np.abs(normed[..., None] - levels[None, None, :]).argmin(axis=-1)
    return (levels[idx] * scale).reshape(w.shape).astype(np.float32)


def uniform_int4_levels() -> NDArray[np.float32]:
    return (np.arange(-7, 8) / 7).astype(np.float32)


def compare(n: int = 64 * 512, seed: int = 0) -> dict[str, float]:
    w = np.random.default_rng(seed).normal(size=n).astype(np.float32)
    return {
        "nf4": float(np.abs(quantize_to_levels(w, nf4_levels()) - w).mean()),
        "int4": float(np.abs(quantize_to_levels(w, uniform_int4_levels()) - w).mean()),
    }


if __name__ == "__main__":
    print(nf4_levels().round(4))
    print(compare())
