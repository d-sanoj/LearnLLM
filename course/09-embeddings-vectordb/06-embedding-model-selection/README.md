# Choosing an embedding model

Module 09 · Embeddings & Vector Databases · lesson 6 of 8

**Goal.** Retrieval-based benchmark harness, dimension and cost trade-offs, MTEB overview.

## Picking a model with evidence

Leaderboards such as **MTEB** (Massive Text Embedding Benchmark) rank models across retrieval, clustering, classification and other tasks. They are a good shortlist, not a decision: your documents, languages and query style matter more than the average score.

Criteria to weigh:

| Criterion | Why it matters |
|---|---|
| Retrieval quality on *your* queries | The only metric that predicts production behaviour |
| Dimension | Storage = N × d × 4 bytes (float32); 1024-d costs 2.7× a 384-d index |
| Max input length | Longer context means fewer, larger chunks |
| Languages | Multilingual models for mixed corpora |
| Latency and hosting | Local CPU model vs paid API; batch throughput |
| Licence | Commercial use terms differ |

A **benchmark harness** needs a small labelled set: queries, a corpus and the IDs of relevant documents per query. Compute **recall@k** (did we find relevant docs in the top k?), **MRR** (how high is the first relevant doc?) and **nDCG@k** (graded, position-discounted relevance).

## Code

`model_eval.py` evaluates any `encode(texts) -> matrix` callable on a labelled set, and `storage_mb` estimates index size. Tests use a tiny dataset where a hashing embedder with more dimensions (fewer collisions) performs at least as well as a heavily colliding one, and check the metrics against hand-computed rankings.

## Exercises

1. Build a 30-query labelled set from your own documents and compare two real models.
2. Add a metric for latency per 1,000 documents.

## Run it

```bash
cd course/09-embeddings-vectordb
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-embedding-model-selection
python model_eval.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- MTEB (Oct 2022)
