# Ports and adapters / Clean Architecture

Module 04 · Layered Architecture & MVC · lesson 6 of 7

**Goal.** LLM provider as a port with fake and rule-based adapters; dependency direction rules.

## Keep the core independent of the outside world

**Hexagonal architecture** (also *ports and adapters*), described by Alistair Cockburn in 2005, puts the application core in the middle. The core defines **ports**, interfaces for what it needs (store tickets, classify text); **adapters** at the edge implement them for a specific technology. **Clean Architecture** (Robert C. Martin, blog post August 2012, book 2017) restates the idea in concentric rings with the same rule: *source code dependencies point inward*.

For AI engineering this is gold: the LLM provider is an **adapter**. The core says "give me a category for this ticket text" through a `Classifier` port. In production the adapter calls a hosted model; in tests it is a deterministic fake; as a cheap fallback it is a keyword rule set. Changing provider never touches business logic.

## Code

- `ticketsvc/ports.py`: the `Classifier` Protocol and a `Classification` result.
- `ticketsvc/core.py`: `triage()` uses only the port and applies business rules (low confidence goes to a human queue).
- `ticketsvc/adapters/fake_llm.py`: a deterministic fake that mimics an LLM's confidence output.
- `ticketsvc/adapters/rule_based.py`: a keyword classifier.
- `test_ports.py`: runs the same core with both adapters, and an `ast` test asserting the core never imports `adapters`.

## Choosing between layered and hexagonal

They are compatible. Layered tells you how to stack; hexagonal tells you to *invert* the dependency on infrastructure, so the database and the LLM sit at the edge.

## Exercises

1. Add a third adapter that always answers "general" with confidence 0.1.
2. Add a `Notifier` port and wire a fake.

## Run it

```bash
cd course/04-architecture-mvc
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-ports-adapters-clean
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Hexagonal architecture (Cockburn, 2005), Clean Architecture (2012)
