# Dense retrieval and MMR

Module 10 · Retrieval-Augmented Generation · lesson 7 of 17

**Goal.** Top-k retrieval, score thresholds and maximal marginal relevance for diversity.

## Getting the right chunks, not just similar ones

Dense retrieval returns the top-k chunks by embedding similarity. Three refinements matter in practice:

- **Choosing k.** Too few misses evidence; too many dilutes the prompt and costs tokens. Retrieve a larger candidate set (say 20) and cut later (reranking, lesson 11).
- **Score thresholds.** A minimum similarity lets the system say "no relevant documents" instead of passing the closest junk to the model. Thresholds are model-specific: calibrate on labelled queries.
- **Diversity.** Near-duplicate chunks (the same paragraph in three versions of a document) waste context. **Maximal marginal relevance** (MMR; Carbonell and Goldstein, 1998) picks items greedily by

  `λ · sim(query, d) − (1 − λ) · max sim(d, already selected)`

  with λ = 1 meaning pure relevance and λ = 0 pure diversity.

## Code

`retrieve.py` implements `DenseRetriever.search(query, k, min_score)` and `mmr(query_vec, doc_vecs, k, lam)` over normalised vectors. Tests show that with duplicates in the corpus, plain top-k returns the duplicates while MMR returns distinct content, that λ = 1 reproduces top-k, and that the threshold yields an empty result for unrelated queries.

## Exercises

1. Tune λ on a labelled set where duplicates exist.
2. Deduplicate at ingestion time instead (near-duplicate detection by similarity > 0.95). What changes?

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-dense-retrieval-mmr
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- MMR (Carbonell and Goldstein, 1998), DPR (Apr 2020)
