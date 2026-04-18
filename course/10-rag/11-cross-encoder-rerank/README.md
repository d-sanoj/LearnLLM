# Reranking with cross-encoders

Module 10 · Retrieval-Augmented Generation · lesson 11 of 17

**Goal.** Two-stage retrieval: recall with bi-encoder, precision with a cross-encoder reranker.

## Two-stage retrieval

A **bi-encoder** (sentence-transformers, module 09) embeds query and document *separately*, so documents can be indexed in advance: fast, but the two never "see" each other. A **cross-encoder** feeds the pair `[CLS] query [SEP] document` through one transformer and outputs a relevance score: much more accurate, but it must run once per candidate at query time.

So production systems use both:

1. **Recall stage**: bi-encoder and/or BM25 fetch 20–100 candidates cheaply.
2. **Precision stage**: a cross-encoder (for example `cross-encoder/ms-marco-MiniLM-L-6-v2`, trained on MS MARCO passage ranking, released 2019) reorders them and the top 3–5 go to the prompt.

Reranking costs latency proportional to the number of candidates, so cap it and batch the pairs. Hosted rerank APIs exist too; they fit behind the same interface.

## Code

`rerank.py` defines a `Reranker` protocol, a `KeywordReranker` fake (exact term overlap with a phrase bonus) used in fast tests, a `CrossEncoderReranker` wrapping sentence-transformers, and `two_stage`, which takes a first-stage ranking and reranks the top N. Tests show reranking moving the truly relevant passage to rank 1; the real cross-encoder test runs when the model is in your Hugging Face cache.

## Exercises

1. Measure reranking latency for 10, 50 and 100 candidates.
2. Rerank the hybrid results from lesson 9.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 11-cross-encoder-rerank
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- BERT passage reranking (Jan 2019)
