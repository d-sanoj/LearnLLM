# Sparse retrieval with BM25

Module 10 · Retrieval-Augmented Generation · lesson 8 of 17

**Goal.** Okapi BM25 implemented and compared with rank-bm25.

## Keyword retrieval still matters

Dense embeddings struggle with exact identifiers, rare names, error codes and numbers ("error E1047", "SKU 88-210"). **BM25** (Okapi BM25, Robertson and colleagues, TREC-3, 1994) is the classic lexical ranking function:

`score(q, d) = Σ_t IDF(t) · f(t,d)·(k1+1) / (f(t,d) + k1·(1 − b + b·|d|/avgdl))`

- `f(t,d)`: term frequency in the document, with **saturation** controlled by `k1` (≈1.2–2.0): the tenth occurrence adds far less than the first.
- `b` (≈0.75): document length normalisation.
- `IDF(t) = ln((N − n_t + 0.5)/(n_t + 0.5) + 1)`: rare terms weigh more.

BM25 needs no model and no GPU, is explainable, and is the standard baseline every retrieval change must beat.

## Code

`bm25.py` implements BM25 from scratch with a simple tokenizer and checks its scores against the `rank-bm25` package (`BM25Okapi` uses a slightly different IDF floor, so the test compares rankings, plus exact scores against a hand computation). Tests also show BM25 finding an exact error code that a dense retriever misses.

## Exercises

1. Add stemming (strip plural "s") and measure the effect on a few queries.
2. Plot how the score of one term changes with its frequency for k1 = 0.5, 1.5, 3.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-bm25-sparse
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- BM25 / Okapi (1994)
