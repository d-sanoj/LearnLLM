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
