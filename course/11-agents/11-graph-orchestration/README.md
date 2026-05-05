# State machines and graph orchestration

Module 11 · Agents & Tool Calling · lesson 11 of 12

**Goal.** A mini graph engine with nodes, edges, state and checkpoints; LangGraph overview.

## Agents as state machines

As agent workflows grow (retries, branches, human approvals, long-running tasks), an implicit loop becomes hard to reason about. Modelling the workflow as a **graph** makes it explicit:

- **State**: a typed dictionary passed between steps (messages, intermediate results, counters).
- **Nodes**: functions `state -> partial update`.
- **Edges**: fixed transitions or **conditional** ones chosen by a router function on the current state; cycles are allowed (that is how loops are expressed).
- **Checkpoints**: the state is saved after each node, so a run can be resumed after a crash or paused for **human-in-the-loop** approval and continued later.
- A **recursion limit** stops runaway cycles.

LangGraph (released by the LangChain team in January 2024) popularised this model for LLM applications; similar ideas exist in workflow engines such as Temporal and AWS Step Functions. Building a tiny engine yourself makes those frameworks easy to read.

## Code

`graph.py` implements `Graph` with `add_node`, `add_edge`, `add_conditional_edge`, an `END` sentinel, a recursion limit, an `interrupt_before` set for approvals and an in-memory checkpointer keyed by thread ID. The example graph drafts a reply, checks it, loops back to revise up to twice, and pauses for approval before sending. Tests cover branching, the cycle limit, interruption and resume from a checkpoint.

## Exercises

1. Persist checkpoints to SQLite (module 08) so runs survive restarts.
2. Add parallel fan-out to two nodes and a join.

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 11-graph-orchestration
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LangGraph (Jan 2024)
