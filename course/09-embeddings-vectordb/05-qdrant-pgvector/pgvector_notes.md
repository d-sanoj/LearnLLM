# pgvector notes

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE chunks (
  id bigserial PRIMARY KEY,
  source text NOT NULL,
  lang text NOT NULL,
  body text NOT NULL,
  embedding vector(384) NOT NULL
);
CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);

-- top 5 English chunks by cosine distance
SELECT id, body, embedding <=> $1 AS distance
FROM chunks
WHERE lang = 'en'
ORDER BY embedding <=> $1
LIMIT 5;
```

| Question | Lean towards pgvector | Lean towards a dedicated vector DB (Qdrant, etc.) |
|---|---|---|
| Already run PostgreSQL? | Yes | No |
| Vectors | Up to tens of millions | Hundreds of millions and more |
| Need joins and transactions with business data | Yes | Rarely |
| Heavy filtered search, multi-tenancy, quantisation options | Basic needs | Advanced needs |
| Operations team | Wants one database | Happy to run another service |

Caveat: with a selective `WHERE` clause an approximate index can return fewer than `LIMIT` rows; raise `hnsw.ef_search` or use iterative index scans (pgvector 0.8+).
