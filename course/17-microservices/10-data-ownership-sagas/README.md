# Data ownership, sagas and outbox

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 10 of 18

**Goal.** Choreographed saga with compensation; transactional outbox pattern.

## Consistency without distributed transactions

When each service owns its data (lesson 6), a business operation spanning services cannot use one database transaction. A **saga** (Garcia-Molina and Salem, 1987; applied to microservices in Chris Richardson's *Microservices Patterns*, 2018) splits it into local transactions, each with a **compensating action** that semantically undoes it.

Example: *escalate a ticket to a paid priority plan*.

1. Billing: reserve credits. Compensation: release credits.
2. Tickets: set priority to `urgent`. Compensation: restore the old priority.
3. Notifications: page the on-call engineer. No compensation (pages cannot be unsent), so do it **last**: a step that cannot be undone should be the pivot or come after it.

If step 2 fails, the saga runs the compensations of completed steps in reverse order.

- **Choreography:** each service reacts to events and emits the next one; no central coordinator. Simple for short flows, harder to follow as flows grow.
- **Orchestration:** a coordinator tells each participant what to do. Easier to read and monitor.

**Transactional outbox.** A service must change its data *and* publish an event; doing both separately risks one succeeding without the other. Instead, write the event to an `outbox` table in the **same local transaction** as the data change. A relay later publishes unsent outbox rows and marks them sent. Publication may repeat (at-least-once), so consumers deduplicate by event id.

## Code

`saga.py` runs a choreographed saga over an in-memory event bus: each participant handles an event, does its local step and emits the next event, or emits a failure event that triggers compensations. `outbox.py` implements the outbox on SQLite with a relay. Tests cover the happy path, failure in the middle with compensation in reverse order, and the outbox's atomicity (a failed transaction leaves neither data nor event) and redelivery.

## Exercises

1. Rewrite the escalation saga as an orchestrator and compare the code.
2. Make the relay crash between publishing and marking sent, and show the consumer still processes the event once.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 10-data-ownership-sagas
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Sagas (1987), Microservices Patterns (2018)
