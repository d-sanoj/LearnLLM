# Non-functional requirements and SLOs

Module 01 · SDLC & Planning Fundamentals · lesson 3 of 6

**Goal.** Latency, cost, quality and availability targets for an AI service; error-budget calculator.

## Beyond features

Functional requirements say what the system does. **Non-functional requirements (NFRs)** say how well: latency, availability, cost, accuracy, privacy. For AI services, NFRs are where projects succeed or fail, because model quality and cost are variable.

## SLI, SLO, SLA

- **SLI** (service level indicator): a measurement, such as "the fraction of requests answered in under 2 seconds".
- **SLO** (objective): the target for an SLI, for example "99.5% of requests in under 2 s over 28 days".
- **SLA** (agreement): a contractual promise with consequences. Teams set SLOs tighter than SLAs.

This vocabulary comes from site reliability engineering practice; the Google SRE book (2016) popularised it.

## Error budgets

If the SLO is 99.9% availability over 30 days, the **error budget** is the remaining 0.1%: about 43 minutes of downtime. While budget remains you can ship risky changes; when it is spent you slow down and fix reliability. A **burn rate** above 1 means the budget will run out before the window ends.

## Code

`slo_budget.py` computes allowed downtime for an availability SLO, the fraction of budget consumed, the burn rate, and checks a latency percentile (p95, p99) against a target from a list of samples using the nearest-rank method.

## AI-specific NFRs

Time to first token, tokens per request (cost), refusal rate, groundedness score, and the share of answers with citations are all measurable and belong in the SLO table.

## Exercises

1. Compute the budget for 99.95% over 7 days.
2. Add a cost SLO: dollars per 1,000 requests.

## Run it

```bash
cd course/01-sdlc-planning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-nfr-slos
python slo_budget.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Google SRE book (2016)
