# Data architecture

Module 18 · Architecture Design for an App Service · lesson 5 of 6

**Goal.** OLTP vs OLAP, polyglot persistence, relational plus vector stores.

## Where the data lives

**OLTP vs OLAP.** Transactional (OLTP) stores serve many small reads and writes with strong consistency (PostgreSQL for tickets). Analytical (OLAP) stores scan large volumes for reports (a warehouse or DuckDB/columnar files for "tickets per category per week"). Running heavy analytics on the OLTP database hurts the product; copy data out through events or change data capture.

**Polyglot persistence** means choosing a store per need, and paying for each one in operations:

| Need | Typical choice |
|---|---|
| Tickets, users, billing | Relational (PostgreSQL) |
| Embeddings for retrieval | Vector index: a dedicated vector DB, or **pgvector** (released 2021) inside PostgreSQL |
| Events, queues | Redis Streams, Kafka |
| Cache, rate limits | Redis |
| Documents, attachments | Object storage (S3-compatible) |
| Reports | Columnar warehouse / Parquet |

**Relational plus vectors.** For many AI products, pgvector in the existing PostgreSQL is the simplest start: one backup, one access-control model, joins between embeddings and metadata (tenant filters!). Move to a dedicated vector database when scale or features (very large indexes, hybrid search tuning, multi-region) demand it.

**Retention and privacy** are data architecture too: prompts and model outputs may contain personal data; decide what is stored, for how long and where.

## Code

`data_choices.py` maps workload descriptions to store recommendations with reasons, counts the operational footprint (number of distinct systems) and warns when a design adds a store that an existing one could serve (e.g. a dedicated vector DB for 50,000 vectors when PostgreSQL is already present). Tests cover the platform's workloads.

## Exercises

1. Add a retention policy field to each workload and flag stores holding personal data longer than 90 days.
2. Estimate pgvector index memory for 2 million 768-dimension float32 vectors.

## Run it

```bash
cd course/18-app-architecture
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-data-architecture
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- pgvector (2021)
