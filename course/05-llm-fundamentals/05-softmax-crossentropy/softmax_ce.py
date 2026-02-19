"""Numerically stable softmax, log-softmax, cross-entropy and perplexity."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

Array = NDArray[np.float64]


def softmax(logits: ArrayLike, axis: int = -1) -> Array:
    x = np.asarray(logits, dtype=np.float64)
    shifted = x - x.max(axis=axis, keepdims=True)
    e = np.exp(shifted)
    return e / e.sum(axis=axis, keepdims=True)


def log_softmax(logits: ArrayLike, axis: int = -1) -> Array:
    x = np.asarray(logits, dtype=np.float64)
    shifted = x - x.max(axis=axis, keepdims=True)
    return shifted - np.log(np.exp(shifted).sum(axis=axis, keepdims=True))


def cross_entropy(logits: ArrayLike, targets: ArrayLike) -> float:
    """Mean negative log-likelihood. ``logits`` is (N, V); ``targets`` holds N class indices."""
    logp = log_softmax(logits)
    t = np.asarray(targets, dtype=np.int64)
    return float(-logp[np.arange(len(t)), t].mean())


def perplexity(mean_loss: float) -> float:
    return float(np.exp(mean_loss))


def softmax_with_temperature(logits: ArrayLike, temperature: float) -> Array:
    if temperature <= 0:
        raise ValueError("temperature must be positive")
    return softmax(np.asarray(logits, dtype=np.float64) / temperature)
