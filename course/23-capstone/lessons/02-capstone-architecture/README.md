# Architecture and ADRs

Module 23 · Capstone: AI Support Platform · lesson 2 of 22

**Goal.** C4 diagrams and decision records for services, data and RAG.

## Draw it, decide it, write it down

The architecture uses the **C4 model** (Simon Brown): a *context* diagram (the system, its users and external systems), a *container* diagram (deployable units and data stores) and *component* diagrams for the interesting parts. Diagrams are Mermaid in Markdown, so they live and change with the code.

The platform is a **modular monolith** (module 18): one deployable FastAPI application with clear internal modules (`auth`, `ingest`, `retrieval`, `llm`, `agent`, `web`) that talk through small interfaces, plus a database and a vector index. Splitting into services later is possible along those seams, but not needed at this scale.

Decisions are recorded as **ADRs** (Michael Nygard, 2011) in `docs/adr/`:

- ADR 0001: record architecture decisions.
- ADR 0002: a modular monolith instead of microservices.
- ADR 0003: hybrid retrieval (dense + BM25 with reciprocal rank fusion and reranking).

Each ADR states context, decision, consequences and the requirement ids it serves.

## Exercises

1. Write ADR 0004 choosing between Chroma and pgvector for the vector index.
2. Add a component diagram for the agent showing the approval gate.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- C4, ADRs (2011)
