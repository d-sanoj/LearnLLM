# Build an LLM gateway

Module 21 · Deployment, MLOps & LLMOps · lesson 9 of 10

**Goal.** Routing, fallback, budget and cache policies across providers.

## One door to many models

An **LLM gateway** sits between your applications and model providers. Projects such as **LiteLLM** (2023) popularised the idea of one OpenAI-compatible API in front of many providers. Responsibilities:

- **Routing:** map a logical model name (`triage-default`) to concrete deployments, by cost, latency, region or tenant.
- **Fallback:** on timeout, rate limit (`429`) or server error, try the next deployment; record which one answered.
- **Budgets:** per tenant spend limits computed from token usage and prices; reject or downgrade when exceeded.
- **Caching:** exact-match (and optionally semantic) caching for deterministic requests (temperature 0).
- **Observability:** one place to log tokens, cost, latency and errors per tenant, model and prompt version.
- **Keys:** applications never see provider keys; the gateway holds them.

Module 07 built a provider abstraction inside one application; the gateway moves that concern into shared infrastructure.

## Code

`gateway/policies.py` holds routing tables, price lists, a budget ledger and an exact-match cache. `gateway/app.py` exposes an OpenAI-style `/v1/chat/completions` that resolves the logical model, checks the tenant budget, serves from cache when allowed, tries deployments in order with fallback on retryable errors, charges the ledger and returns usage, cost and the deployment used in headers. Providers are injected callables, so tests use scripted fakes.

## Exercises

1. Add latency-based routing: prefer the deployment with the lowest recent p50 latency.
2. Add a downgrade policy: when a tenant is above 80 % of budget, route to the cheaper model.

## Run it

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-llm-gateway
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LiteLLM (2023)
