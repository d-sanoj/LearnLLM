# Kickoff: charter and requirements

Module 23 · Capstone: AI Support Platform · lesson 1 of 22

**Goal.** Final charter, requirements, scope and success metrics, from the planning module.

## One product, every practice

The capstone builds the **AI Support Platform** that the course has used as its running example: customers ask questions and get answers **grounded in the help centre with citations**; an **agent** can look things up and file tickets (with approval for anything risky); support staff see tickets in a small **web UI**. It is built over 22 lessons in one project, `course/23-capstone/project/`, and every lesson leaves the project green: lint, types and tests pass.

The kickoff produces two documents from the planning module (module 01):

- `docs/charter.md`: problem, goals and non-goals, stakeholders, success metrics, constraints, risks, milestones.
- `docs/requirements.md`: user stories with acceptance criteria, functional requirements (FR-x) and non-functional requirements (NFR-x) with measurable targets. Later lessons reference these ids in tests and ADRs, giving **traceability** from requirement to code.

Scope discipline matters more than ambition in a capstone: the non-goals section is as important as the goals.

## Exercises

1. Add one requirement of your own (for example, a Spanish-language help centre) and trace it through the lessons that would change.
2. Rewrite one success metric so it could be measured automatically from the platform's own telemetry.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Agile Manifesto (2001), ADRs (2011)
