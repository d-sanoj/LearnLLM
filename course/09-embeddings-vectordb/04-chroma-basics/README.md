# Vector database basics with Chroma

Module 09 · Embeddings & Vector Databases · lesson 4 of 8

**Goal.** Collections, metadata filters, persistence and CRUD on a local Chroma store.

## A database for vectors

A vector database stores **embeddings with IDs, documents and metadata**, and answers similarity queries combined with metadata filters. Chroma is an open-source option that runs in-process (ideal for prototypes and tests) or as a server.

Core operations:

- `get_or_create_collection(name, metadata={"hnsw:space": "cosine"})`: a collection fixes the distance metric.
- `add` / `upsert(ids, embeddings, documents, metadatas)`: IDs are yours; make them stable (for example a hash of source and chunk number) so re-ingestion updates instead of duplicating.
- `query(query_embeddings, n_results, where={...})`: metadata filters use operators such as `$eq`, `$in`, `$gte`, `$and`.
- `delete(ids=...)` or `delete(where=...)`.
- `PersistentClient(path)` stores data on disk; `EphemeralClient()` keeps it in memory.

Chroma can embed text for you with a default embedding function, but this course always passes embeddings explicitly: the embedding model is a deliberate choice, and tests must not download models.

## Code

`chroma_demo.py` wraps a collection in a small `DocStore` with `upsert`, `search` (with an optional `where` filter) and `delete_source`. Tests use the hashing embedder and check filtering, upsert-overwrites, deletion and persistence across client instances.

## Exercises

1. Add a `$gte` date filter on a `published` metadata field.
2. Compare query results for `cosine` and `l2` collections.

## Run it

```bash
cd course/09-embeddings-vectordb
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-chroma-basics
python chroma_demo.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Chroma (Feb 2023)
