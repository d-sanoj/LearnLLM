"""Vectorised similarity search with NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

Array = NDArray[np.float64]


def normalize(matrix: Array) -> Array:
    """Scale each row to unit length; all-zero rows stay zero."""
    matrix = np.atleast_2d(np.asarray(matrix, dtype=np.float64))
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    safe = np.where(norms == 0, 1.0, norms)
    return matrix / safe


def cosine_similarity(query: Array, matrix: Array) -> Array:
    """Cosine similarity of one query vector against every row of ``matrix``."""
    q = normalize(query)[0]
    return normalize(matrix) @ q


def top_k(scores: Array, k: int) -> list[int]:
    """Indices of the k largest scores, best first."""
    if k < 1:
        raise ValueError("k must be >= 1")
    k = min(k, len(scores))
    part = np.argpartition(-scores, k - 1)[:k]
    return [int(i) for i in part[np.argsort(-scores[part], kind="stable")]]


def search(query: Array, matrix: Array, k: int = 3) -> list[tuple[int, float]]:
    scores = cosine_similarity(query, matrix)
    return [(i, float(scores[i])) for i in top_k(scores, k)]
