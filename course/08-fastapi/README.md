# 08 · Building APIs with FastAPI

REST services around models: validation, DI, streaming, persistence, testing and API standards.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-03-24T20:22:38Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [REST and HTTP semantics](01-rest-http-basics/) | REST (Fielding, 2000), RFC 9110 (Jun 2022) |
| 02 | [First FastAPI service](02-fastapi-hello/) | FastAPI (Dec 2018), OpenAPI 3.0 (Jul 2017) |
| 03 | [Request and response models](03-request-response-models/) | Pydantic v2 (Jun 2023) |
| 04 | [Dependency injection in FastAPI](04-fastapi-dependencies/) | FastAPI Annotated dependencies (0.95, Mar 2023) |
| 05 | [An LLM-backed endpoint](05-llm-endpoint/) | LLM client port (this course) |
| 06 | [Streaming endpoints](06-streaming-endpoints/) | SSE (2015) |
| 07 | [Lifespan, background tasks, concurrency](07-lifespan-background/) | FastAPI lifespan (0.93, Mar 2023) |
| 08 | [Persistence with SQLAlchemy 2.0](08-sqlalchemy-persistence/) | SQLAlchemy 2.0 (Jan 26 2023) |
| 09 | [Database migrations with Alembic](09-alembic-migrations/) | Alembic (2011) |
| 10 | [Errors, middleware and request IDs](10-errors-middleware/) | RFC 9457 Problem Details (Jul 2023) |
| 11 | [Testing APIs](11-api-testing/) | httpx (2019), Starlette TestClient (2018) |
| 12 | [API design standards](12-api-design-standards/) | RFC 9457 (Jul 2023), OpenAPI 3.1 (Feb 2021) |
