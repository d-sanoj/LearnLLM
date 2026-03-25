# Persistence with SQLAlchemy 2.0

Module 08 · Building APIs with FastAPI · lesson 8 of 12

**Goal.** Declarative models, sessions and repositories on SQLite.

## Storing tickets in a database

**SQLAlchemy** (2006) is the standard Python SQL toolkit and ORM. Version **2.0** (26 January 2023) unified the API around `select()` statements and full type annotations with `Mapped[...]` and `mapped_column()`. This module pins the 2.x release available on the lesson's date.

## Pieces

- **Engine**: connection pool for a database URL (`sqlite:///tickets.db`, `postgresql+psycopg://...`).
- **Declarative models**: classes mapped to tables with typed columns.
- **Session**: a unit of work (module 04): add objects, `commit()` or `rollback()`. One session per request, closed afterwards.
- **Repository**: our own class hiding queries behind domain methods, so services never write SQL.

SQLite is ideal for development and tests (a file, or `:memory:`); production usually runs PostgreSQL. Keep schema creation out of application start-up in production: the next lesson uses migrations.

## Code

- `app/db.py`: engine and session factory from a URL, with SQLite foreign keys enabled.
- `app/orm.py`: `Ticket` and `Comment` models with a one-to-many relationship.
- `app/repo.py`: `TicketRepository` with `add`, `get`, `list_by_status` (paginated) and `add_comment`.

Tests use a fresh in-memory database per test and check queries, ordering, relationships, cascading deletes and rollback.

## Exercises

1. Add an index on `status` and check it with `inspect(engine).get_indexes("tickets")`.
2. Add a `search(text)` method using `ilike`.

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-sqlalchemy-persistence
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- SQLAlchemy 2.0 (Jan 26 2023)
- Care: SQLAlchemy 2.1 is only in beta (2.1.0b1, Jan 21 2026): this module pins the stable 2.0 line.
