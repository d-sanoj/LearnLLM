# Requirements

## User stories
- **US-1** As a customer, I want to ask a question in plain language and get an answer with links to the articles it
  came from, so I can trust it.
  - Given an article covers the question, the answer cites at least one article it used.
  - Given no article covers it, the assistant says so and offers to open a ticket.
- **US-2** As a customer, I want the assistant to open a ticket for me with the details I already gave.
- **US-3** As an agent, I want to see open tickets for my tenant with category and priority.
- **US-4** As an admin, I want to upload or update help articles and have answers use them within minutes.

## Functional requirements
| Id | Requirement |
|---|---|
| FR-1 | `POST /ask` returns an answer, citations and a `refused` flag; `POST /ask/stream` streams tokens with SSE |
| FR-2 | Answers use only documents of the caller's tenant |
| FR-3 | Ingestion is idempotent: re-ingesting an unchanged document changes nothing |
| FR-4 | The agent can search knowledge, create tickets and read ticket status; creating tickets needs confirmation |
| FR-5 | Users authenticate with OIDC; access is controlled by role scopes |
| FR-6 | Staff can list tickets in a web page; customers can chat in a web page |

## Non-functional requirements
| Id | Requirement | Target |
|---|---|---|
| NFR-1 | Latency | p95 time to first token < 2 s at 20 requests/s |
| NFR-2 | Quality | Golden-set retrieval recall@5 >= 0.9, refusal accuracy >= 0.9 |
| NFR-3 | Availability | 99.9 % monthly for `/ask` |
| NFR-4 | Privacy | No raw emails, phone numbers or card numbers in prompts or logs |
| NFR-5 | Cost | Per-tenant daily budget enforced by the gateway |
| NFR-6 | Maintainability | Lint, types and tests pass on every commit; coverage of core modules by tests |
