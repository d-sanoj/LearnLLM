# Repository and Unit of Work

Module 04 · Layered Architecture & MVC · lesson 4 of 7

**Goal.** Abstract repositories with in-memory and file-backed implementations; transactional unit of work.

## Hiding persistence behind an interface

A **repository** (Eric Evans, *Domain-Driven Design*, 2003; also in Martin Fowler's *Patterns of Enterprise Application Architecture*, 2002) behaves like an in-memory collection of domain objects: `add`, `get`, `list`. The service asks for tickets; it does not know whether they come from memory, a JSON file or a SQL database.

A **Unit of Work** (Fowler, PoEAA, 2002) groups several changes into one transaction: either all are saved (`commit`) or none are (`rollback`).

## Contract tests

Every implementation of a repository must behave the same. Write the tests *once* and run them against each implementation with a parametrized fixture. This is a **contract test** and it is how you keep the fake and the real database honest with each other.

## Code

- `ticketsvc/models.py`: the `Ticket` dataclass.
- `ticketsvc/repository.py`: an abstract `TicketRepository` (a `Protocol`), `InMemoryRepository` and `JsonFileRepository` (stores a JSON document, writing atomically through a temporary file and `os.replace`).
- `ticketsvc/uow.py`: `UnitOfWork`, a context manager that snapshots the repository on entry, commits on success and restores the snapshot if the block raises.
- `test_repository.py`: contract tests run against both repositories, and unit-of-work rollback tests.

## Exercises

1. Add `delete(ticket_id)` to the Protocol and both implementations; the contract tests should guide you.
2. Make the unit of work roll back if `commit()` was never called.

## Run it

```bash
cd course/04-architecture-mvc
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-repository-unit-of-work
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- PoEAA (Fowler, 2002)
