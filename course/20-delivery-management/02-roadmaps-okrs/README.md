# Roadmaps, OKRs and prioritisation

Module 20 · Delivery & Project Management · lesson 2 of 5

**Goal.** RICE and weighted scoring; OKRs for the capstone.

## Deciding what comes next

A **roadmap** communicates direction and order, not dates carved in stone. Two common formats: *Now / Next / Later* (themes, low date precision) and timeline roadmaps (milestones with confidence levels).

**Prioritisation frameworks** make trade-offs explicit:

- **RICE** (popularised by Intercom, 2016): `score = Reach × Impact × Confidence / Effort`. Reach = users per quarter; Impact on a 0.25–3 scale; Confidence 50–100 %; Effort in person-months.
- **Weighted scoring:** criteria (customer value, risk reduction, strategic fit, cost) with weights that the team agrees on *before* scoring.
- **Cost of delay / WSJF:** what does waiting cost per week, divided by job size (used for the tech-debt register in module 18).

**OKRs** (Objectives and Key Results; popularised by John Doerr's *Measure What Matters*, 2018): an inspiring qualitative **objective** with 2–4 measurable **key results**. Key results are outcomes, not tasks: "groundedness ≥ 85 % on the evaluation set" is a key result; "build an evaluation set" is an initiative that serves it. Scoring is usually 0.0–1.0, with ~0.7 considered a good stretch result.

For AI features, put **quality and cost measures** in the key results alongside adoption, or the team will optimise one at the expense of the others.

## Code

`prioritise.py` implements RICE, weighted scoring with validated weights and an OKR scorer that computes progress for each key result (including "lower is better" metrics such as latency) and flags key results that are really tasks (no number or no target). Tests use the capstone's candidate features and OKRs.

## Exercises

1. Score the capstone backlog from lesson 1 with RICE and compare the order with MoSCoW.
2. Write one OKR for the evaluation work in module 12 and score it from your results.

## Run it

```bash
cd course/20-delivery-management
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-roadmaps-okrs
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- RICE (Intercom, 2016), OKR book (2018)
