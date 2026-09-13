# Design: enterprise knowledge assistant

## 1. Requirements

Functional
- Employees ask questions in chat (web and Slack-style integration); answers cite source documents.
- Only documents the employee may read are used (permissions mirrored from the source systems).
- Feedback (thumbs up/down) and escalation to a human owner.

Non-functional
- 30,000 employees, 40 % daily active, 6 questions per active user per workday.
- p95 time to first token ≤ 2 s; full answer p95 ≤ 10 s.
- 99.9 % availability during business hours.
- Data stays in the company's cloud region; prompts and answers retained 30 days.
- Cost target: below $0.01 per answered question on average.

## 2. Estimates (from `capacity_model.py`)

| Quantity | Value |
|---|---|
| Questions per day | 72,000 |
| Peak QPS (8-hour day, peak factor 3) | 7.5 |
| Model calls per second at peak after a 25 % semantic-cache hit rate | 5.62 |
| Concurrent generations at peak (Little's Law, 7 s each) | 39.4 |
| Peak output tokens per second | 1,688 |
| API cost per month (illustrative prices) | $2,398 |
| Cost per question | $0.0011 |
| Self-hosted replicas needed (1,500 tok/s each, 30 % headroom) | 2 |
| Vector index size (2 M chunks × 768 dims × float32, + 50 % overhead) | 9.2 GB |

## 3. Architecture

```mermaid
flowchart LR
    user["Employee<br/>[Person]"] -->|"HTTPS / SSE"| gw["Gateway<br/>[Container]"]
    gw -->|"verify token, rate limit"| idp["Identity provider<br/>[External System]"]
    gw -->|"ask"| orch["Assistant service<br/>[Container]"]
    orch -->|"semantic cache (scoped by permission set)"| cache[("Redis<br/>[Database]")]
    orch -->|"permission-filtered search"| vec[("Vector index<br/>[Database]")]
    orch -->|"completions, fallback chain"| llm["LLM providers<br/>[External System]"]
    ingest["Ingestion workers<br/>[Container]"] -->|"chunks, embeddings, ACLs"| vec
    ingest -->|"pull documents and ACLs"| src["Wiki, HR, IT systems<br/>[External System]"]
```

## 4. Deep dives

**Permission-aware retrieval.** Each chunk stores the ACL group ids of its document. A query carries the user's group ids (from the token, refreshed from the directory every 15 minutes) and the vector search applies a mandatory filter. The semantic cache key includes a hash of the user's permission set, so a cached answer is only reused by users with identical access.

**Serving.** Start with an API provider: at ~5.6 model calls/s peak, API cost is far below two always-on GPU replicas' fixed cost plus operations. Revisit at 10× volume. Use streaming (SSE) for TTFT and a fallback chain: primary model → secondary provider → smaller model → "search results only" answer.

**Ingestion.** Queue-based workers (module 19 lesson 7) re-embed changed documents; deletions and ACL changes propagate within 15 minutes; a nightly reconciliation compares source ACLs with the index.

## 5. Reliability and cost

- Rate limits: 30 questions/user/hour and a department token budget per day.
- Degradation order under load: skip reranking → shorter context → refuse low-priority bulk use.
- Bottleneck at 10× (75 QPS peak): provider rate limits and spend first, then vector search latency; mitigations are a second provider contract, a larger cache hit rate through FAQ pre-generation, and index sharding by department.

## 6. Decisions and open questions

- ADR-001: API provider first, self-hosting re-evaluated at 500 k questions/day.
- ADR-002: one vector index with mandatory ACL filter plus a namespace per business unit.
- Open: legal review of 30-day retention; whether Slack integration needs separate consent.
