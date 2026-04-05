# Qdrant and pgvector compared

Module 09 · Embeddings & Vector Databases · lesson 5 of 8

**Goal.** Qdrant local mode with payload filtering; pgvector trade-offs in a decision table.

## Two more stores worth knowing

**Qdrant** is a vector database written in Rust. Its Python client has a **local mode** (`QdrantClient(":memory:")` or `QdrantClient(path=...)`) that runs the same API in-process, so code written against it moves to a server unchanged. Points carry a vector and a JSON **payload**; filters (`must`, `should`, `must_not` with `FieldCondition`, `MatchValue`, `Range`) are applied during the vector search rather than afterwards, so filtered queries still return `k` results.

**pgvector** is a PostgreSQL extension adding a `vector` column type, distance operators (`<->` L2, `<=>` cosine, `<#>` negative inner product) and IVFFlat and HNSW indexes. Its appeal: one database, transactions, joins and backups you already run. See `pgvector_notes.md` for a decision table.

## Code

`qdrant_local.py` creates a collection, upserts points with payloads and runs filtered queries through `query_points`. Tests run entirely in memory with the hashing embedder and check payload filters, range filters and that filtering happens before the top-k cut.

## Exercises

1. Recreate the collection with `Distance.DOT` and explain any ranking change.
2. Write the equivalent pgvector SQL for the filtered query in `search`.

## Run it

```bash
cd course/09-embeddings-vectordb
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-qdrant-pgvector
python qdrant_local.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Qdrant (2021), pgvector (2021)
