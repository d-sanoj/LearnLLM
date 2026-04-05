import numpy as np
import pytest

from ann_faiss import benchmark, build, clustered_data, code_bytes, set_search_params

K = 10


@pytest.fixture(scope="module")
def setup() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    data = clustered_data(4000, 32, seed=3)
    queries = clustered_data(100, 32, seed=4)
    _, truth = build("flat", data).search(queries, K)
    return data, queries, truth


def test_flat_index_is_exact(setup: tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    data, queries, truth = setup
    assert benchmark(build("flat", data), truth, queries, K).recall == 1.0


def test_more_probes_never_hurts_ivf(setup: tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    data, queries, truth = setup
    index = build("ivf", data, nlist=32)
    set_search_params(index, nprobe=1)
    low = benchmark(index, truth, queries, K).recall
    set_search_params(index, nprobe=32)
    high = benchmark(index, truth, queries, K).recall
    assert high >= low
    assert high == pytest.approx(1.0)


def test_hnsw_recall_rises_with_ef(setup: tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    data, queries, truth = setup
    index = build("hnsw", data, M=16)
    set_search_params(index, ef_search=10)
    low = benchmark(index, truth, queries, K).recall
    set_search_params(index, ef_search=200)
    high = benchmark(index, truth, queries, K).recall
    assert high >= low
    assert high > 0.95


def test_pq_compresses(setup: tuple[np.ndarray, np.ndarray, np.ndarray]) -> None:
    data, _, _ = setup
    pq = build("ivfpq", data, nlist=16, m=8, nbits=8)
    assert code_bytes(pq) == 8
    assert code_bytes(build("flat", data)) == 32 * 4
