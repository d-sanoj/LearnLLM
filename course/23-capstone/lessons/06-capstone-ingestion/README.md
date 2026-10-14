# Document ingestion service

Module 23 · Capstone: AI Support Platform · lesson 6 of 22

**Goal.** Parsing, chunking and indexing pipeline with idempotent updates.

## Getting knowledge in, safely and repeatably

Ingestion turns help-centre articles into searchable chunks (module 10), now as a service with the guarantees production needs:

- **Parsing:** Markdown is split at `##` headings into sections; the `#` heading becomes the document title. Headings are kept with each chunk so citations can point to a section, not just a document.
- **Chunking:** sections longer than `max_chars` are split at paragraph, then sentence boundaries with a small overlap, so no chunk cuts a sentence in half.
- **Idempotency (FR-3):** each document's content hash is stored. Re-ingesting unchanged content is a no-op; changed content replaces the document's chunks and increments its version; deletion removes chunks from the database *and* the index. Running the same ingestion twice gives the same state, which makes retries (lesson 13's job queue) safe.
- **Tenant scoping:** every document and chunk is stored and indexed under its tenant.

The index is behind a small `Indexer` protocol (upsert and delete), so ingestion does not care whether it talks to the in-memory hybrid index from lesson 07 or to Chroma.

`sample_data.py` holds a small help centre for two tenants used by tests, evaluations and the demo.

## Exercises

1. Add support for plain-text and HTML documents (strip tags, keep headings).
2. Record ingestion events (created, updated, unchanged, deleted) in an audit table.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- RAG ingestion (this course)
