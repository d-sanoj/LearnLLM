import numpy as np

from knn import normalize, recall_at_k, scores, top_k


def test_metrics_on_known_vectors() -> None:
    q = np.array([[1.0, 0.0]], dtype=np.float32)
    c = np.array([[2.0, 0.0], [0.0, 1.0]], dtype=np.float32)
    np.testing.assert_allclose(scores(q, c, "dot"), [[2.0, 0.0]])
    np.testing.assert_allclose(scores(q, c, "cosine"), [[1.0, 0.0]], atol=1e-6)
    np.testing.assert_allclose(scores(q, c, "l2"), [[-1.0, -np.sqrt(2)]], atol=1e-6)


def test_cosine_and_l2_rank_identically_on_unit_vectors() -> None:
    rng = np.random.default_rng(1)
    c = normalize(rng.normal(size=(200, 16)).astype(np.float32))
    q = normalize(rng.normal(size=(5, 16)).astype(np.float32))
    a, _ = top_k(q, c, 10, "cosine")
    b, _ = top_k(q, c, 10, "l2")
    np.testing.assert_array_equal(a, b)


def test_top_k_matches_full_sort() -> None:
    rng = np.random.default_rng(2)
    c = rng.normal(size=(500, 8)).astype(np.float32)
    q = rng.normal(size=(3, 8)).astype(np.float32)
    idx, sc = top_k(q, c, 7, "dot")
    expected = np.argsort(-(q @ c.T), axis=1)[:, :7]
    np.testing.assert_array_equal(idx, expected)
    assert np.all(np.diff(sc, axis=1) <= 0)


def test_k_larger_than_corpus_and_recall() -> None:
    c = np.eye(3, dtype=np.float32)
    idx, _ = top_k(c[0], c, 10)
    assert idx.shape == (1, 3)
    assert recall_at_k(idx, idx) == 1.0
    assert recall_at_k(np.array([[0, 9]]), np.array([[0, 1]])) == 0.5
