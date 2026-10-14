# ADR 0002: Modular monolith with service-ready seams

- Status: accepted
- Date: 2026-10-14
- Requirements: NFR-1, NFR-6

## Context
The platform has distinct concerns (auth, ingestion, retrieval, generation, agent, UI) but one small team and modest
traffic (tens of requests per second). Microservices would add network hops, deployment and observability overhead
(module 17) without a scaling or team-autonomy need.

## Decision
Build one FastAPI application with internal modules that depend on each other only through small interfaces
(`Embedder`, `LLMProvider`, repository functions). Ingestion runs as a background job in the same codebase and can be
deployed as a separate worker process from the same image.

## Consequences
- Simple local development, one CI pipeline, one image.
- Module boundaries are enforced by review and import rules, not by the network.
- If ingestion or generation needs independent scaling, those modules can be extracted along their interfaces.
