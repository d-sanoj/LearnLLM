# Semantic search service

Module 09 · Embeddings & Vector Databases · lesson 8 of 8

**Goal.** Small FastAPI service over a vector store with filters; tests with deterministic embeddings.

## Wrapping search in a service

This lesson combines module 08 and this module: a FastAPI service with

- `POST /documents`: index documents with metadata (upsert by ID),
- `GET /search?q=...&k=5&tag=...`: semantic search with an optional metadata filter,
- `DELETE /documents/{id}`,
- `GET /healthz`.
