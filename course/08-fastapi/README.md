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
