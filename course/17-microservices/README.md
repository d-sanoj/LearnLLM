# 17 · Microservices: Plan, Build, Test, Ship

An AI Support Platform of small services, planned, built, tested and containerised. Containers cannot run on this box, so images are linted and services run natively.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-07-21T20:24:24Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Monolith vs microservices](01-monolith-vs-microservices/) | Microservices article (Fowler and Lewis, Mar 2014) |
| 02 | [Decomposition and bounded contexts](02-bounded-contexts/) | DDD (2003), Event Storming (2013) |
| 03 | [Planning the platform](03-platform-planning/) | Service catalog practice |
| 04 | [API-first with OpenAPI](04-api-first-openapi/) | OpenAPI 3.1 (Feb 2021) |
| 05 | [Service 1: API gateway](05-gateway-service/) | API Gateway pattern (2014) |
| 06 | [Service 2: Ticket service](06-ticket-service/) | Database per service (2014) |
| 07 | [Service 3: AI triage service](07-triage-service/) | LLM port (this course) |
| 08 | [Synchronous calls and circuit breakers](08-sync-communication/) | Circuit Breaker (Nygard, 2007; Fowler, 2014) |
| 09 | [Asynchronous messaging and events](09-async-messaging/) | RabbitMQ (2007), Kafka (2011), Redis Streams (Oct 2018) |
| 10 | [Data ownership, sagas and outbox](10-data-ownership-sagas/) | Sagas (1987), Microservices Patterns (2018) |
| 11 | [Idempotency and delivery guarantees](11-idempotency-delivery/) | Idempotency keys (Stripe API, 2015) |
| 12 | [Configuration, discovery and 12-factor](12-config-discovery-12factor/) | Twelve-Factor App (2011) |
| 13 | [Testing microservices I: unit and component](13-testing-unit-component/) | Test pyramid (2009) |
| 14 | [Testing II: contract tests](14-testing-contracts/) | Pact (2013), OpenAPI 3.1 (2021) |
| 15 | [Testing III: integration and end-to-end](15-testing-integration-e2e/) | Practice |
| 16 | [Containerising with Docker](16-dockerfile-best-practices/) | Docker (Mar 2013), multi-stage builds (May 2017) |
| 17 | [Docker Compose for the platform](17-docker-compose-platform/) | Compose Specification (Apr 2020) |
| 18 | [CI/CD with GitHub Actions](18-ci-cd-github-actions/) | GitHub Actions (GA Nov 2019) |
