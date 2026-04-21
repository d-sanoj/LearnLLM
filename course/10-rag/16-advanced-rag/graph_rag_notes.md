# GraphRAG notes

GraphRAG (Edge et al., "From Local to Global: A Graph RAG Approach to Query-Focused Summarization", Microsoft Research, April 2024) indexes in four steps:

1. **Extract** entities and relationships from every chunk with an LLM.
2. **Build** a graph; merge duplicate entities.
3. **Detect communities** (Leiden algorithm) at several levels.
4. **Summarise** each community with an LLM ahead of time.

Query modes:

- **Local search**: start from entities in the question and gather their neighbourhood plus source chunks; good for specific multi-hop questions.
- **Global search**: map-reduce over community summaries; good for "what are the themes" questions.

| Consider it when | Avoid it when |
|---|---|
| Questions span many documents or need themes | Questions are lookups answered by one chunk |
| Entities and relations matter (org charts, systems, cases) | The corpus changes hourly (re-extraction is costly) |
| You can afford LLM extraction over the whole corpus | Budget is tight |
