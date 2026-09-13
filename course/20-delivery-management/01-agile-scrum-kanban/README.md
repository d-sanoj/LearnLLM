# Agile in practice: Scrum and Kanban

Module 20 · Delivery & Project Management · lesson 1 of 5

**Goal.** Scrum events, Kanban WIP limits and a backlog built from the capstone charter.

## Two ways to run the work

**Scrum** (the *Scrum Guide*, first published 2010) works in fixed **sprints** (1–4 weeks) with three accountabilities (Product Owner, Scrum Master, Developers) and five events: Sprint, Sprint Planning, Daily Scrum, Sprint Review and Sprint Retrospective. Artefacts are the Product Backlog, the Sprint Backlog and the Increment, each with a commitment (Product Goal, Sprint Goal, Definition of Done).

**Kanban** (David J. Anderson's book, 2010) visualises flow on a board and **limits work in progress (WIP)** per column. You pull work when capacity frees up; there are no fixed iterations. You measure **cycle time** (start → done) and **throughput** (items per week) and improve flow by removing bottlenecks.

| | Scrum | Kanban |
|---|---|---|
| Cadence | Fixed sprints | Continuous flow |
| Commitment | Sprint Goal | WIP limits and service levels |
| Change mid-cycle | Avoided within a sprint | Any time, if WIP allows |
| Fits | Product development with planned increments | Support, operations, mixed interrupt-driven work |

AI teams often mix them: sprints for product features, a Kanban lane for evaluation runs, data labelling and incidents. Machine-learning work is uncertain, so time-box experiments ("spikes") and make "done" include an evaluation result, not just merged code.

`backlog.yaml` turns the capstone charter from module 01 (lesson 6) into epics and stories with estimates, acceptance criteria and MoSCoW priority.

## Code

`board.py` is a Kanban board with WIP limits (moves that exceed a limit are refused), cycle-time and throughput metrics from move timestamps, and sprint planning that fills a sprint from the prioritised backlog up to the team's velocity. Tests cover WIP enforcement, metrics, planning, and that every Must item in the backlog has acceptance criteria.

## Exercises

1. Add a "blocked" flag and report how long items spent blocked.
2. Plan three sprints from `backlog.yaml` at velocity 13 and check which milestone each completes.

## Run it

```bash
cd course/20-delivery-management
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-agile-scrum-kanban
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Scrum Guide (2010), Kanban (Anderson, 2010)
