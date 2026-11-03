# 23 · Capstone: AI Support Platform

One product built over 22 days with every practice from the course: RAG answers with citations, agent tools, auth, tests, containers, CI and runbooks.

## Layout

- `lessons/` holds one README per capstone step.
- `project/` is the AI Support Platform itself, a single Python package with its own `pyproject.toml`.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e ".[dev]"
make check
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Kickoff: charter and requirements](lessons/01-capstone-kickoff/) | Agile Manifesto (2001), ADRs (2011) |
| 02 | [Architecture and ADRs](lessons/02-capstone-architecture/) | C4, ADRs (2011) |
| 03 | [Scaffold and quality gates](lessons/03-capstone-scaffold/) | Layout and tooling (this course) |
| 04 | [Domain model and persistence](lessons/04-capstone-domain-persistence/) | SQLAlchemy 2.0 (2023) |
| 05 | [Authentication and authorization](lessons/05-capstone-auth/) | OIDC, JWT (2014-15) |
| 06 | [Document ingestion service](lessons/06-capstone-ingestion/) | RAG ingestion (this course) |
| 07 | [Hybrid retrieval and reranking](lessons/07-capstone-retrieval/) | Hybrid search, RRF (2009) |
| 08 | [LLM gateway module](lessons/08-capstone-llm-gateway/) | LLM client (this course) |
| 09 | [Q&A API with citations and streaming](lessons/09-capstone-qa-api/) | SSE (2015) |
| 10 | [Agent tools for ticketing](lessons/10-capstone-agent-tools/) | Tool calling, MCP (2024) |
| 11 | [Evaluation suite and CI gate](lessons/11-capstone-evals/) | Evals (this course) |
| 12 | [Observability](lessons/12-capstone-observability/) | OpenTelemetry, Prometheus (2019, 2015) |
| 13 | [Rate limits, caching and queues](lessons/13-capstone-limits-cache-queue/) | System design patterns (this course) |
| 14 | [Security hardening](lessons/14-capstone-security/) | OWASP LLM Top 10 (2023-2025) |
| 15 | [LoRA intent router](lessons/15-capstone-lora-router/) | LoRA, PEFT (2021, 2023) |
| 16 | [Web UI: the MVC view](lessons/16-capstone-web-ui/) | Jinja2 (2008) |
| 17 | [Containers for the platform](lessons/17-capstone-docker/) | Docker (2013), Compose Spec (2020) |
| 18 | [CI/CD pipeline](lessons/18-capstone-cicd/) | GitHub Actions (2019) |
| 19 | [Load testing and tuning](lessons/19-capstone-load-test/) | Locust (2011+) |
| 20 | [Kubernetes manifests and runbook](lessons/20-capstone-k8s-runbook/) | Kubernetes (2014) |
| 21 | [Release v1.0 and demo](lessons/21-capstone-release/) | SemVer 2.0.0 (2013) |
| 22 | [Documentation, retrospective and next steps](lessons/22-capstone-docs-retro/) | Practice |
