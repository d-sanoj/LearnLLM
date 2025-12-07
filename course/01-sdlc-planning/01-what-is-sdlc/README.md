# What is the SDLC?

Module 01 · SDLC & Planning Fundamentals · lesson 1 of 6

**Goal.** Waterfall to iterative to agile to DevOps; a phase/artifact model that validates a project plan.

## The idea

The **software development life cycle (SDLC)** is the set of stages a piece of software passes through from idea to retirement. Every team has one, written down or not: *plan → requirements → design → build → test → release → operate → maintain*.

## How models differ

- **Waterfall** (Winston Royce, 1970, who actually described it as risky when done in one pass) runs the stages once, in order. It suits fixed, well-understood requirements.
- **Iterative / incremental** repeats a smaller loop so feedback arrives earlier.
- **Agile** (the Agile Manifesto, February 2001) makes the loop short (days to weeks) and treats requirements as something you learn.
- **DevOps** (term popularised from 2009) closes the loop between building and operating: the same team ships, monitors and fixes.

AI engineering adds loops of its own: data and prompt changes, model evaluation, and drift monitoring. The stages are the same, but "test" now includes *evaluation* and "operate" includes *watching quality*, not just uptime.

## Code: a phase and artifact model

`sdlc_phases.py` models each phase as a name plus the **artifacts** it must produce (for example, *requirements* must produce a requirements document and acceptance criteria). `validate_plan()` takes a project plan (phase → artifacts you intend to produce) and reports what is missing. It is deliberately tiny: the point is that a plan can be checked, not eyeballed.

## Exercises

1. Add an `operate` artifact for "runbook" and see which plans start failing.
2. Add a `loop_back` helper that says which phases to repeat when evaluation fails.

## Run it

```bash
cd course/01-sdlc-planning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-what-is-sdlc
python sdlc_phases.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Waterfall paper (1970), Agile Manifesto (Feb 2001), DevOps (2009)
