# Idempotent ingestion pipeline

Module 10 · Retrieval-Augmented Generation · lesson 6 of 17

**Goal.** Content hashing, upserts, incremental re-index and deletion of stale chunks.

## Ingest once, update forever

Documents change. A naive "delete everything and re-embed" ingestion wastes money and causes downtime; an append-only one leaves stale and duplicate chunks that poison answers. An **idempotent** pipeline gives the same index no matter how many times it runs:

1. **Stable chunk IDs** from `source` + chunk position (or content).
2. **Content hashes** per document: if the hash is unchanged since the last run, skip it entirely.
3. **Upsert** changed chunks by ID.
4. **Delete stale chunks**: a document that now has fewer chunks, or was removed from the source, must lose its old chunks.
5. A **manifest** (here a JSON file; in production a table) records `source -> (hash, chunk_ids)`.

Run it from a scheduler or a webhook on document change; the manifest makes the run cheap when nothing changed.

## Code

`ingest.py` contains `Ingestor`, which takes a folder, a chunker, an embedding function and a store (an in-memory dict here; Chroma from module 09 fits the same interface). It returns an `IngestReport` (added, updated, unchanged, deleted). Tests run ingestion twice (second run is a no-op), modify a file, shrink a file and delete a file, checking the store after each step.

## Exercises

1. Store the embedding model name in the manifest and force a full re-index when it changes.
2. Make the ingestor process files in parallel.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-ingestion-pipeline
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Idempotent pipelines (data-eng practice)
