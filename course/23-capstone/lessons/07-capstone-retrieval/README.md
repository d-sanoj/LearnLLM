# Hybrid retrieval and reranking

Module 23 · Capstone: AI Support Platform · lesson 7 of 22

**Goal.** Dense, BM25 and fusion with reranker; evaluated on a golden set.

## Finding the right paragraph

Retrieval implements ADR 0003. For each query, within the caller's tenant only:

1. **Dense search:** embed the query and rank chunks by cosine similarity. The `Embedder` protocol has two implementations: `SentenceTransformerEmbedder` (`all-MiniLM-L6-v2`, module 09) for real use, and `HashingEmbedder`, a deterministic offline stand-in that hashes normalised words (with a small synonym table) into a vector, so tests run without downloads.
2. **Sparse search:** BM25 (`rank-bm25`) over plain tokens catches exact terms like `E-2210`.
3. **Fusion:** reciprocal rank fusion (Cormack et al., 2009) combines the two rankings: `score = Σ 1 / (k + rank)`, with `k = 60`. RRF needs no score calibration between methods.
4. **Reranking:** the top candidates can be rescored by a cross-encoder (`CrossEncoderReranker`, module 10) or, offline, by `OverlapReranker`.

Each hit also carries a **relevance** value (the dense cosine similarity), which lesson 09 uses for the **refusal threshold**: if even the best hit is not relevant enough, the platform refuses instead of guessing.

The index keeps vectors in NumPy by default; `ChromaStore` stores them in **Chroma** instead (in-memory client with telemetry off), behind the same methods.

Quality is measured, not assumed: `evaluate()` computes **recall@k** and **MRR** on a golden set, and the tests check that hybrid retrieval is at least as good as either method alone on it.

## Exercises

1. Run the golden set with `SentenceTransformerEmbedder` and `CrossEncoderReranker` and compare with the offline stand-ins.
2. Tune `rrf_k` and the candidate count and plot recall@3.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Hybrid search, RRF (2009)
