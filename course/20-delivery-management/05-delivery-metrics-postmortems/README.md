# Delivery metrics and postmortems

Module 20 · Delivery & Project Management · lesson 5 of 5

**Goal.** DORA metrics from commit data, blameless postmortem and runbook templates.

## Measuring delivery and learning from failure

The **DORA** research programme, published in the book *Accelerate* (Forsgren, Humble and Kim, March 2018), found four metrics that predict software delivery performance:

| Metric | Question | Elite teams (2018 report) |
|---|---|---|
| Deployment frequency | How often do we deploy to production? | On demand, several per day |
| Lead time for changes | Commit to running in production | Under one hour |
| Change failure rate | Share of deployments causing a failure | 0–15 % |
| Time to restore service | Failure to recovery | Under one hour |

Use them to see trends for one team, not to rank teams; any metric becomes a target and gets gamed. AI teams should add their own quality signals (evaluation scores per release, regressions caught by the eval gate).

**Blameless postmortems** (popularised by Etsy's John Allspaw around 2012) analyse incidents to fix systems, not people: a timeline, impact, contributing factors (plural: there is rarely one root cause), what went well, and action items with owners and dates. People describe what they knew and did at the time without fear of punishment, which is the only way to learn what really happened.

`postmortem_template.md` is the template, with a runbook section so that the next responder has concrete steps.

## Code

`dora.py` computes the four metrics from deployment and incident records, and reads commit timestamps from a git repository with `git log` to compute lead times. Tests build a temporary git repository with dated commits, deployments and incidents, then check every metric.

## Exercises

1. Compute the metrics weekly and plot the trend for the last quarter.
2. Fill in the postmortem template for the "triage service returned 500s" incident from module 17's failure-mapping lesson.

## Run it

```bash
cd course/20-delivery-management
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-delivery-metrics-postmortems
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Accelerate / DORA (Mar 2018), blameless postmortems (2012)
