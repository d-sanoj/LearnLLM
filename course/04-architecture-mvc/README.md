# 04 · Layered Architecture & MVC

MVC and layered design on a small Ticket Triage service.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-02-02T21:09:33Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/04-architecture-mvc
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [MVC explained](01-mvc-explained/) | MVC (Reenskaug, 1979) |
