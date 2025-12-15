# Risks, scope and milestones

Module 01 · SDLC & Planning Fundamentals · lesson 6 of 6

**Goal.** MoSCoW scoping, risk register scoring, and the draft charter for the capstone project.

## Three tools for keeping a project honest

### Scope with MoSCoW

MoSCoW prioritisation (Dai Clegg, 1994) labels each requirement **Must**, **Should**, **Could** or **Won't (this time)**. The rule that makes it work: Musts must fit in about 60% of the available time, so there is slack for the unknown. If everything is a Must, nothing is.

### Risks with a register

A **risk register** lists things that might go wrong, each scored by **likelihood × impact** (1 to 5 each), with an owner and a mitigation. Review it regularly and retire risks that are gone. Typical AI risks: provider outage, cost overrun, poor answer quality, data leakage, model deprecation.

### Milestones

A milestone is an observable outcome ("search returns cited answers for the policy corpus"), not an activity ("work on search").

## Code

`risk_register.py` scores and sorts risks, filters the ones above a threshold, and checks that every Must requirement is covered by at least one milestone. `load_risks()` reads a register from YAML (PyYAML's `safe_load`), so risks can live in a reviewable text file. `capstone_charter.md` is the first draft of the charter for the course's capstone product, written using these tools.

## Exercises

1. Add a risk for "model provider changes pricing" and see where it ranks.
2. Add a check that no more than 60% of effort is Must.

## Run it

```bash
cd course/01-sdlc-planning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-risks-scope-milestones
python risk_register.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- MoSCoW (1994)
