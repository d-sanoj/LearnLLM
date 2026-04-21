# Advanced RAG patterns

Module 10 · Retrieval-Augmented Generation · lesson 16 of 17

**Goal.** Multi-hop retrieval, router and GraphRAG overview with a toy knowledge graph.

## When one retrieval is not enough

Some questions cannot be answered from a single chunk:

- **Multi-hop**: "Who manages the team that owns the billing service?" needs *billing service → owner team* and then *team → manager*. Iterative retrieval answers the first hop, extracts the bridge entity, and retrieves again with it.
- **Routing**: questions about HR policy, product docs and live order status belong to different indexes or tools. A **router** (rules, a classifier or an LLM call) picks the source before retrieval.
- **Global questions**: "What are the main themes across all incident reports?" no top-k can answer. **GraphRAG** (Microsoft Research, April 2024) extracts entities and relations into a knowledge graph, clusters it into communities, pre-summarises each community, and answers global questions from those summaries. See `graph_rag_notes.md`.

Each pattern adds latency, cost and failure modes, so adopt one only when your golden set shows the simpler pipeline failing on that question type.

## Code

`multihop.py` contains a toy knowledge base of facts, a keyword retriever, a `two_hop` answerer that extracts the bridge entity from the first hit, a rule-based `route` function, and a tiny knowledge graph with breadth-first path finding as a GraphRAG-style alternative. Tests show single-hop retrieval missing the answer while two-hop and graph traversal find it, and check routing.

## Exercises

1. Generalise `two_hop` to `n_hop` with a hop limit.
2. Replace the rule router with an LLM call returning structured output, and test it with a fake.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 16-advanced-rag
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- GraphRAG (Apr 2024)
