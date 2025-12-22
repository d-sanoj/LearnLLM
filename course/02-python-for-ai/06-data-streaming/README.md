# Files, JSON and streaming data

Module 02 · Python for AI Engineering · lesson 6 of 7

**Goal.** Generators and JSONL for large corpora; memory-safe batching.

## Process data that does not fit in memory

Corpora can be gigabytes. A **generator** (`yield`, Python 2.2, 2001) produces items one at a time, so memory stays flat no matter how large the input. **Pipelines** chain generators: read lines, parse, filter, batch.

Tools:

- `for line in file` already streams.
- **JSON Lines** (one JSON object per line) is the standard format for large datasets and training data because you can append and stream it.
- `itertools.batched` (Python 3.12, October 2023) groups an iterable into tuples of size n; older code used `islice` loops.
- `itertools.islice`, `chain` and `tee` compose streams.

## Code

`streaming.py` reads a JSONL file lazily (skipping blank lines and reporting the line number of bad JSON), filters records, batches them, and writes JSONL back. Tests prove laziness by consuming only the first record of a generator and checking that later lines were never parsed.

This shape reappears in the RAG ingestion pipeline: load → clean → chunk → embed in batches → store.

## Exercises

1. Add a `count_by(key)` reducer that never holds all records.
2. Write a generator that yields overlapping windows of size n.

## Run it

```bash
cd course/02-python-for-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-data-streaming
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Generators (PEP 255, 2001), JSON Lines (2013)
