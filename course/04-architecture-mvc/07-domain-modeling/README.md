# Domain modelling (DDD-lite)

Module 04 · Layered Architecture & MVC · lesson 7 of 7

**Goal.** Entities, value objects and aggregates; module project: Ticket Triage service end to end.

## Model the business, not the database

**Domain-Driven Design** (Eric Evans, *Domain-Driven Design: Tackling Complexity in the Heart of Software*, August 2003) argues that code should use the language of the business and keep rules inside the domain objects. The "lite" version used here needs three building blocks:

- **Entity**: has an identity that persists as its data changes (a `Ticket`).
- **Value object**: defined by its values, immutable and validated on creation (`Email`, `Priority`).
- **Aggregate**: a cluster of objects changed through one root that protects the invariants (a `Ticket` with its `Comment`s; you add comments through the ticket).

Rules such as "a closed ticket cannot receive comments" live in the entity, so no caller can forget them. This is the opposite of an **anemic domain model**, where objects are bags of fields and rules are scattered in services.

## Module project: Ticket Triage service

`ticketsvc/domain.py` holds `Email`, `Priority`, `Status` and the `Ticket` aggregate with explicit state transitions. `ticketsvc/triage.py` is the application service: it takes a `Classifier` port and a repository, creates a ticket, classifies it, assigns priority and escalates low-confidence cases. `test_triage_service.py` exercises the whole flow end to end with fakes. This service is the seed of the capstone's triage component.

## Ubiquitous language

Use the same words in code, tests and conversations. If support staff say "escalate", the method is `escalate()`.

## Exercises

1. Add a `reassign(agent)` transition with its own rule.
2. Add an `is_overdue(now)` query to the aggregate.

## Run it

```bash
cd course/04-architecture-mvc
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-domain-modeling
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Domain-Driven Design (Evans, 2003)
