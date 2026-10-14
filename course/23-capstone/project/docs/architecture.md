# Architecture

## Context
```mermaid
flowchart LR
  customer([Customer]) --> platform[AI Support Platform]
  agent([Support agent]) --> platform
  admin([Admin]) --> platform
  platform --> llm[(LLM provider)]
  platform --> idp[(OIDC identity provider)]
```

## Containers
```mermaid
flowchart LR
  subgraph platform[AI Support Platform]
    api[FastAPI app<br/>API + web UI] --> db[(SQL database)]
    api --> vec[(Vector index)]
    worker[Ingestion worker] --> db
    worker --> vec
  end
  api --> gw[LLM gateway module] --> llm[(LLM provider)]
  api --> idp[(OIDC provider)]
  api --> metrics[(Prometheus / traces)]
```

## Components of the API
| Module | Responsibility | Depends on |
|---|---|---|
| `auth` | Verify OIDC tokens, map roles to scopes | identity provider JWKS |
| `domain`, `db` | Entities, repository, migrations | SQL database |
| `ingest` | Parse, chunk and index documents idempotently | `db`, `retrieval` |
| `retrieval` | Dense + BM25 search, fusion, reranking | vector index |
| `llm` | Provider port, retries, cache, budgets | provider adapters |
| `api.qa` | `/ask` and `/ask/stream` with citations | `retrieval`, `llm`, `auth` |
| `agent`, `tools` | Tool-using assistant with approval gates | `retrieval`, `db` |
| `telemetry` | Logs, traces, metrics | |
| `limits`, `jobs` | Rate limits, semantic cache, job queue | |
| `security` | PII redaction, injection screening | |
| `web` | Server-rendered chat and admin pages | `api.qa`, `db` |

## Request flow for `/ask`
1. `auth` verifies the bearer token and checks the `ask` scope.
2. `limits` applies the tenant's rate limit; `security` redacts PII and screens for injection.
3. `retrieval` finds the tenant's top chunks; if the best score is below the threshold the answer is a refusal.
4. `llm` generates an answer from a prompt containing numbered sources; citations are parsed and validated.
5. `telemetry` records latency, tokens and cost.
