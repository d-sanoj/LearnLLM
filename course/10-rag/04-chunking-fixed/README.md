# Chunking I: fixed windows

Module 10 · Retrieval-Augmented Generation · lesson 4 of 17

**Goal.** Character and token windows with overlap; no-loss property tests.

## Fixed-size windows

Chunks must be small enough to be specific (one embedding per idea) and large enough to carry context. The simplest strategy is a **sliding window**:

- `size`: window length, in characters or **tokens** (tokens match model limits and cost),
- `overlap`: shared length between neighbours so a sentence cut at a boundary still appears whole in one chunk.

The step is `size − overlap`; the overlap must be smaller than the size. Typical starting points are 200–500 tokens with 10–20 % overlap, then tune against your retrieval metrics (lesson 14).

A useful invariant is **no loss**: removing the overlaps and concatenating the chunks reproduces the original text exactly. Property-style tests check it for many random inputs (a seeded random loop here, so the module needs no Hypothesis dependency).

## Code

`chunk_fixed.py` implements `chunk_chars` and `chunk_tokens` (using `tiktoken`-style token IDs from any `encode`/`decode` pair; the tests use a whitespace tokenizer) and `reassemble`. Tests loop over hundreds of random strings and sizes to check no-loss, size limits and overlap length.

## Exercises

1. Measure how many chunks a 10,000-word document yields at 256/32 vs 512/64 tokens.
2. Snap chunk ends to the nearest sentence boundary within 10 % of `size`.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-chunking-fixed
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- tiktoken (Dec 2022)
