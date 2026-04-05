"""Exact vs approximate search with FAISS: flat, IVF, IVF-PQ and HNSW."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Literal

import faiss
import numpy as np
from numpy.typing import NDArray

Kind = Literal["flat", "ivf", "ivfpq", "hnsw"]


def clustered_data(n: int, d: int, centers: int = 20, seed: int = 0) -> NDArray[np.float32]:
    rng = np.random.default_rng(seed)
    c = rng.normal(size=(centers, d)) * 4
    x = c[rng.integers(0, centers, n)] + rng.normal(size=(n, d))
    return np.ascontiguousarray(x, dtype=np.float32)


def build(kind: Kind, data: NDArray[np.float32], **opt: int) -> Any:
    d = data.shape[1]
    index: Any
    if kind == "flat":
        index = faiss.IndexFlatL2(d)
    elif kind == "ivf":
        index = faiss.IndexIVFFlat(faiss.IndexFlatL2(d), d, opt.get("nlist", 32))
    elif kind == "ivfpq":
        index = faiss.IndexIVFPQ(
            faiss.IndexFlatL2(d), d, opt.get("nlist", 32), opt.get("m", 8), opt.get("nbits", 8)
        )
    else:
        index = faiss.IndexHNSWFlat(d, opt.get("M", 16))
        index.hnsw.efConstruction = opt.get("efConstruction", 40)
    if not index.is_trained:
        index.train(data)
    index.add(data)
    return index


def set_search_params(index: Any, nprobe: int = 1, ef_search: int = 16) -> None:
    if hasattr(index, "nprobe"):
        index.nprobe = nprobe
    if hasattr(index, "hnsw"):
        index.hnsw.efSearch = ef_search


@dataclass
class Result:
    recall: float
    ms_per_query: float


def benchmark(index: Any, truth: NDArray[np.int64], queries: NDArray[np.float32], k: int) -> Result:
    start = time.perf_counter()
    _, found = index.search(queries, k)
    elapsed = (time.perf_counter() - start) * 1000 / len(queries)
    hits = sum(len(set(f) & set(t)) for f, t in zip(found.tolist(), truth.tolist(), strict=True))
    return Result(hits / truth.size, elapsed)


def code_bytes(index: Any) -> int:
    """Bytes stored per vector by the index's encoding."""
    if isinstance(index, faiss.IndexIVFPQ):
        return int(index.pq.code_size)
    return int(index.d * 4)


if __name__ == "__main__":
    data = clustered_data(20_000, 64)
    queries = data[:200] + 0.1
    _, truth = build("flat", data).search(queries, 10)
    for kind in ("ivf", "ivfpq", "hnsw"):
        idx = build(kind, data)  # type: ignore[arg-type]
        for p in (1, 8):
            set_search_params(idx, nprobe=p, ef_search=16 * p)
            r = benchmark(idx, truth, queries, 10)
            print(f"{kind:6} probe/ef x{p}: recall={r.recall:.3f} {r.ms_per_query:.3f} ms/q")
