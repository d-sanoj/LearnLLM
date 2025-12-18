import math

import numpy as np
import pytest

from vector_ops import cosine_similarity, normalize, search, top_k


def test_normalize_unit_rows_and_zero_safe():
    m = normalize(np.array([[3.0, 4.0], [0.0, 0.0]]))
    assert np.allclose(m[0], [0.6, 0.8])
    assert np.allclose(m[1], [0.0, 0.0])


def test_cosine_matches_python_loop():
    rng = np.random.default_rng(0)
    matrix = rng.normal(size=(50, 16))
    query = rng.normal(size=16)

    def slow(a, b):
        return sum(x * y for x, y in zip(a, b, strict=True)) / (
            math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
        )

    expected = [slow(query, row) for row in matrix]
    assert np.allclose(cosine_similarity(query, matrix), expected)


def test_cosine_is_scale_invariant():
    q = np.array([1.0, 2.0, 3.0])
    m = np.array([[2.0, 4.0, 6.0], [-1.0, -2.0, -3.0]])
    assert np.allclose(cosine_similarity(q, m), [1.0, -1.0])


def test_top_k_orders_and_clamps():
    scores = np.array([0.1, 0.9, 0.5, 0.7])
    assert top_k(scores, 2) == [1, 3]
    assert top_k(scores, 10) == [1, 3, 2, 0]
    with pytest.raises(ValueError):
        top_k(scores, 0)


def test_search_returns_index_and_score():
    m = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    hits = search(np.array([1.0, 0.1]), m, k=2)
    assert [i for i, _ in hits] == [0, 2]
    assert hits[0][1] > hits[1][1]
