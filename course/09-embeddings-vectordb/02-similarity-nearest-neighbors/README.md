# Similarity and nearest neighbours

Module 09 · Embeddings & Vector Databases · lesson 2 of 8

**Goal.** Cosine, dot and L2 metrics and exact top-k search with vectorised NumPy.

## Measuring closeness

Three metrics dominate vector search:

| Metric | Formula | Notes |
|---|---|---|
| Dot product | `a·b` | Fast; rewards large norms |
| Cosine | `a·b / (‖a‖‖b‖)` | Angle only; equals dot product for unit vectors |
| L2 distance | `‖a − b‖` | For unit vectors, `‖a−b‖² = 2 − 2cos` so the ranking matches cosine |

**Exact k-nearest-neighbour search** compares the query with every vector: O(N·d) per query. With NumPy this is one matrix multiply followed by `argpartition` (O(N)) instead of a full sort (O(N log N)). Exact search is the ground truth that approximate indexes (next lesson) are measured against, and it is perfectly adequate up to roughly a few hundred thousand vectors.

## Code

`knn.py` implements the three metrics in vectorised form, a `top_k` that uses `argpartition` and handles batches of queries, and a `recall_at_k` helper reused in the next lesson. Tests check the metrics against hand-computed values, prove that cosine and L2 agree on normalised data, and compare `top_k` with a brute-force sort.

## Exercises

1. Time `argpartition` against `argsort` for N = 10⁶.
2. Show a case where dot product and cosine disagree on the top result.

## Run it

```bash
cd course/09-embeddings-vectordb
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-similarity-nearest-neighbors
python knn.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Vector space model (1975)
