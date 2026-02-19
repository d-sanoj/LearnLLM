# KV cache and the context window

Module 05 · LLM Fundamentals · lesson 12 of 15

**Goal.** Cached decoding equals uncached decoding; memory and speed measurements.

## Why generation is fast (and memory-hungry)

A model generates one token at a time. Naively, each new token re-runs attention over the whole sequence, recomputing keys and values for tokens that have not changed. The **KV cache** stores each layer's keys and values for past tokens; at each step the model computes Q, K and V only for the new token, appends K and V to the cache and attends over it.

- Without a cache, generating n tokens costs roughly O(n²) projection work; with it, O(n).
- The cache uses memory: 2 × layers × KV heads × head dimension × sequence length × batch × bytes per value. For long contexts and many concurrent users it dominates GPU memory, which is why serving systems such as vLLM (PagedAttention, 2023) manage it like virtual memory.
- **Multi-Query Attention** (Noam Shazeer, "Fast Transformer Decoding: One Write-Head is All You Need", November 2019) shares one K/V head across all query heads to shrink the cache; **Grouped-Query Attention** (Ainslie et al., 2023) is the middle ground used by most current open models.

The **context window** is the maximum sequence length the model was trained for. Past it, quality collapses or the request is rejected; long-context models extend it with position-encoding tricks and memory-efficient attention.

## Code

`kv_cache.py` defines a single-layer causal attention model with two paths: `forward_full` (recompute everything) and `forward_step` (one token plus a cache). The test proves the cached outputs equal the full outputs at every position, the cache grows by one entry per step, and `cache_bytes()` matches the formula.

## Exercises

1. Time 200 steps with and without the cache.
2. Add a `max_len` and evict the oldest entries (a sliding window).

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 12-kv-cache-context
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Fast Transformer Decoding / MQA (Nov 2019)
