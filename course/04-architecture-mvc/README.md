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
| 02 | [MVC in web frameworks](02-mvc-web-frameworks/) | Rails (2004), Django (2005) |
| 03 | [Layered architecture](03-layered-architecture/) | Layered patterns (POSA, 1996) |
| 04 | [Repository and Unit of Work](04-repository-unit-of-work/) | PoEAA (Fowler, 2002) |
| 05 | [Dependency injection](05-dependency-injection/) | Inversion of Control article (Fowler, 2004) |
| 06 | [Ports and adapters / Clean Architecture](06-ports-adapters-clean/) | Hexagonal architecture (Cockburn, 2005), Clean Architecture (2012) |
| 07 | [Domain modelling (DDD-lite)](07-domain-modeling/) | Domain-Driven Design (Evans, 2003) |
