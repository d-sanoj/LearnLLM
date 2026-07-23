# Decomposition and bounded contexts

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 2 of 18

**Goal.** Bounded contexts and event storming for the support platform; dependency checks.

## Drawing service boundaries

Domain-Driven Design (Eric Evans, 2003) offers the **bounded context**: a part of the system inside which a model and its words have one meaning. "Ticket" means a customer conversation in Support, a work item in Engineering and a billable incident in Billing. Good service boundaries follow bounded contexts, not database tables.

**Event storming** (Alberto Brandolini, around 2013) is a workshop technique to find them: write domain events in past tense on sticky notes (`TicketOpened`, `TicketTriaged`, `ReplyDrafted`, `TicketResolved`), place commands and actors, then cluster.

For the AI Support Platform, `context_map.md` identifies these contexts:

| Context | Owns | Publishes |
|---|---|---|
| Ticketing | Tickets, status, history | `TicketOpened`, `TicketResolved` |
| Triage | Category, priority, summary (via LLM) | `TicketTriaged` |
| Knowledge | Help articles, embeddings | `ArticlePublished` |
| Identity | Users, tenants, roles | `UserInvited` |
| Gateway (edge) | Nothing: routing and auth only | none |

**Context map relationships:** upstream contexts publish, downstream contexts consume. Triage is downstream of Ticketing; Ticketing must never call Triage synchronously in its write path. The map should be a **directed acyclic graph**: cycles mean two contexts cannot change independently.

## Code

`context_map.py` encodes contexts and dependencies, detects cycles, reports which contexts would be affected by a change (reverse reachability) and checks that every event has exactly one owning context. Tests run these checks on the platform map and on a deliberately broken one.

## Exercises

1. Add a Billing context consuming `TicketResolved` and check the map stays acyclic.
2. Run a 30-minute event storming session on a domain you know and record the events.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-bounded-contexts
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- DDD (2003), Event Storming (2013)
