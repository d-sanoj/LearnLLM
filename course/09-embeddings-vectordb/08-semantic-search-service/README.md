# Semantic search service

Module 09 · Embeddings & Vector Databases · lesson 8 of 8

**Goal.** Small FastAPI service over a vector store with filters; tests with deterministic embeddings.

## Wrapping search in a service

This lesson combines module 08 and this module: a FastAPI service with

- `POST /documents`: index documents with metadata (upsert by ID),
- `GET /search?q=...&k=5&tag=...`: semantic search with an optional metadata filter,
- `DELETE /documents/{id}`,
- `GET /healthz`.

Design choices:

- **Store behind a port.** `search/store.py` defines a `VectorStore` protocol and an in-memory NumPy implementation; a Chroma or Qdrant adapter can replace it without touching the API.
- **Embedder as a dependency.** The app factory takes an embedder, so tests inject the deterministic hashing embedder and production injects a sentence-transformers model.
- **Bounded inputs.** `k` is limited (1–50), queries must be non-empty, and batches are capped.
- **Scores in responses.** Returning the similarity lets clients apply their own thresholds and helps debugging.

## Code

Tests use `TestClient` to index documents, search with and without a tag filter, overwrite a document by ID, delete it, and check validation errors for bad `k` or empty queries.

## Exercises

1. Implement a `ChromaStore` adapter that satisfies the same protocol and run the tests against it.
2. Add a `min_score` query parameter.

## Run it

```bash
cd course/09-embeddings-vectordb
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-semantic-search-service
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Combines the lessons above
