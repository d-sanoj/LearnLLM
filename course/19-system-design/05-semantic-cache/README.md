# Caching II: semantic cache

Module 19 · System Design for AI Services · lesson 5 of 12

**Goal.** Embedding-similarity cache for LLM answers with thresholds and safety rules.

## Reusing answers to similar questions

An exact-match cache misses "How do I reset my password?" vs "how can I reset my password". A **semantic cache** (popularised for LLM apps by projects such as GPTCache, March 2023) embeds the query and returns a cached answer when a previous query is similar enough.

Getting it right is mostly about **when not to hit**:

- **Threshold:** cosine similarity above a tuned value (e.g. 0.9). Too low returns wrong answers confidently; too high gives few hits. Tune it on labelled pairs of paraphrases and near-misses ("reset password" vs "reset 2FA").
- **Scope keys:** only match within the same tenant, user permission set, model version and prompt version. An answer computed with tenant A's documents must never serve tenant B.
- **Do not cache** personalised or time-sensitive answers (account balances, "today"), or answers that used tools with side effects.
- **TTL and invalidation** when the underlying documents change.
- **Measure** hit rate *and* a sample of hit correctness.

## Code

`semantic_cache.py` implements the cache over an embedding function with scope keys, threshold, TTL, a "do not cache" rule set and stats. Tests use a deterministic bag-of-words embedder so similarity is predictable, plus an optional test with `sentence-transformers/all-MiniLM-L6-v2` skipped unless the model and library are available locally. They check paraphrase hits, near-miss misses, tenant isolation, TTL and the no-cache rules.

## Exercises

1. Build a labelled set of 30 query pairs and pick the threshold that maximises precision at ≥ 30 % hit rate.
2. Store embeddings in Redis with a vector index instead of in memory.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-semantic-cache
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- GPTCache (Mar 2023)
