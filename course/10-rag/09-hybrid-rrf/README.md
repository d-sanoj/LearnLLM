# Hybrid search and RRF

Module 10 · Retrieval-Augmented Generation · lesson 9 of 17

**Goal.** Fuse dense and BM25 rankings with Reciprocal Rank Fusion; show gains on a golden set.

## Combining dense and sparse retrieval

Dense retrieval understands paraphrases ("time off" ≈ "annual leave"); BM25 nails exact tokens ("error E1047"). **Hybrid search** runs both and merges the rankings.

Scores from the two systems are on different scales, so adding them is fragile. **Reciprocal Rank Fusion** (RRF; Cormack, Clarke and Büttcher, SIGIR 2009) uses only ranks:

`RRF(d) = Σ_systems 1 / (k + rank_s(d))`, with `k = 60` by default.

A document ranked high by either system rises; one ranked high by both rises most. RRF needs no tuning and no score normalisation, which is why most vector databases offer it built in.

## Code

`hybrid.py` contains a toy "semantic" embedder (it maps synonyms to shared concepts and, like many real models, handles numeric codes poorly), BM25 from `rank-bm25`, and `rrf`. A small golden set mixes paraphrase questions and identifier lookups. Tests show dense alone fails the identifier queries, BM25 alone fails the paraphrases, and RRF achieves the best recall@1 overall.

## Exercises

1. Try weighted RRF (multiply each system's term by a weight) and find the best weight on the golden set.
2. Compare RRF with min-max score normalisation plus a weighted sum.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-hybrid-rrf
python hybrid.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Reciprocal Rank Fusion (2009)
