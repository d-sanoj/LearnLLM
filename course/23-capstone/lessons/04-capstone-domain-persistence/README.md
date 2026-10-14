# Domain model and persistence

Module 23 · Capstone: AI Support Platform · lesson 4 of 22

**Goal.** Tickets, users, documents and conversations with migrations.

## The nouns of the platform

The domain model (module 04's *Model* in MVC) uses **SQLAlchemy 2.x** typed mappings (`Mapped[...]`, `mapped_column`). Note: this project pins **SQLAlchemy 2.1**, while module 08 used 2.0; the APIs used here are the same, but check the 2.1 changelog if you copy code between them.

Entities: `User` (tenant, email, role), `Document` (tenant, source, title, content hash, version), `Chunk` (document pieces used for retrieval and citations), `Ticket` (subject, body, category, priority, status) and `Message` (conversation history). Every row carries a `tenant`, and every repository method takes the tenant explicitly: **tenant isolation** (FR-2) is enforced in one place instead of in every query.

One 2.1 difference shows up immediately: `Result.tuples()` is deprecated because rows now unpack directly, so `db.py` iterates rows without it.

Business rules live with the model: tickets move `open → pending → resolved`, may be reopened, and cannot jump from `open` straight to `resolved` without an agent touching them (the support lead's rule).

Schema changes go through **Alembic** migrations. `migrations/versions/0001_init.py` creates the schema; a test runs `alembic upgrade head` on a fresh SQLite database and checks that the migrated schema matches the models, so the two cannot drift.

## Exercises

1. Add a `tags` column to tickets with a migration `0002` and a downgrade.
2. Add a repository method that returns ticket counts per status for a tenant.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- SQLAlchemy 2.0 (2023)
- Care: SQLAlchemy 2.1 is pinned here but 2.0 in the FastAPI module: expect small API differences.
