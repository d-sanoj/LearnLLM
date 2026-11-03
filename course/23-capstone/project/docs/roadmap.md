# Roadmap after v1.0.0

Ordered by value and risk. Each item names the requirement or retrospective action it serves.

## Next (1.1)
1. **Staging deployment and real load test** (NFR-1, NFR-3; retrospective): deploy the Kubernetes manifests to a staging
   cluster, run Locust, and set the HPA and uvicorn workers from measurements.
2. **Real model adapters behind flags** (FR-1): OpenAI-compatible and local model adapters for `LLMProvider`, evaluated
   on the golden set before switching any tenant.
3. **Feedback loop** (NFR-2): "Was this helpful?" in the chat page; negative feedback becomes golden-set candidates.

## Later (1.2+)
4. **Multi-turn conversations** (US-1): include recent turns in retrieval and the prompt, with tests for follow-ups.
5. **PostgreSQL and pgvector** (ADR 0004 to write): one datastore for documents, chunks and vectors.
6. **Agent tools for staff** (US-3): summarise a ticket thread and draft a reply for agent approval.

## Not planned
- Automated refunds or account changes (charter non-goal).
- Voice channels.
