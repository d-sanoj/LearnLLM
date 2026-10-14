# ADR 0003: Hybrid retrieval with fusion and reranking

- Status: accepted
- Date: 2026-10-14
- Requirements: FR-1, FR-2, NFR-2

## Context
Help-centre questions mix natural language ("my money hasn't come back") with exact terms (error codes, plan names).
Dense embeddings handle paraphrase; BM25 handles exact terms. Module 10 showed each alone misses cases on our data.

## Decision
Retrieve candidates with both a dense index and BM25, combine them with reciprocal rank fusion (k = 60), then rerank the
top candidates with a cross-encoder when available. All queries filter by tenant before ranking. Tests use a
deterministic hashing embedder and overlap reranker so they run offline.

## Consequences
- Better recall on the golden set than either method alone (measured in lesson 07).
- Two indexes to keep in sync; ingestion updates both in one operation.
- The reranker adds latency; it is limited to the top 20 candidates.
