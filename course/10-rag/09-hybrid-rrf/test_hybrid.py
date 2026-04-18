from hybrid import DOCS, bm25_rank, dense_rank, recall_at_1, rrf


def test_rrf_by_hand() -> None:
    fused = rrf([[1, 2, 3], [3, 1, 2]], k=60)
    assert fused[0] == 1
    assert set(fused) == {1, 2, 3}


def test_rrf_rewards_agreement() -> None:
    assert rrf([[0, 1], [1, 0], [1, 2]])[0] == 1


def test_dense_misses_codes_bm25_misses_paraphrases() -> None:
    assert dense_rank("what does E2210 mean", DOCS)[0] != 3
    assert bm25_rank("how much holiday time off each month", DOCS)[0] != 0
    assert dense_rank("how much holiday time off each month", DOCS)[0] == 0
    assert bm25_rank("what does E2210 mean", DOCS)[0] == 3


def test_hybrid_beats_both() -> None:
    dense, sparse, hybrid = (recall_at_1(n) for n in ("dense", "bm25", "hybrid"))
    assert hybrid > dense
    assert hybrid > sparse
    assert hybrid == 1.0
