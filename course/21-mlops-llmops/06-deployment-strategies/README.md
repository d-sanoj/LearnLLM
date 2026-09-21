# Deployment strategies

Module 21 · Deployment, MLOps & LLMOps · lesson 6 of 10

**Goal.** Blue/green, canary and feature flags simulated with a traffic router.

## Releasing without holding your breath

*Continuous Delivery* (Humble and Farley, 2010) argued that releasing should be a routine, low-risk, push-button event. Strategies that make it so:

| Strategy | How | Rollback | Cost |
|---|---|---|---|
| **Rolling** | Replace instances a few at a time | Roll forward or back gradually | Low |
| **Blue/green** | Run the new version (green) beside the old (blue); switch all traffic at once | Switch back instantly | Two full environments during the switch |
| **Canary** | Send a small share (1 % → 5 % → 25 % → 100 %) to the new version while comparing metrics | Set the share to 0 | Needs good metrics and automation |
| **Shadow** | Copy traffic to the new version, discard its responses | Nothing to roll back | Double compute; no user impact |
| **Feature flags** | Ship code dark; enable per user, tenant or percentage at runtime | Turn the flag off | Flag debt if not cleaned up |

For LLM changes (a new model or prompt), **shadow** and **canary** are especially useful: shadow traffic lets you score the new version's outputs offline with your evaluators, then a canary checks real user signals (thumbs-down rate, escalations, latency, cost) before full rollout.

Canary routing should be **sticky**: hash the user or tenant id so each user consistently sees one version.

## Code

`rollout.py` implements a router with sticky percentage-based canary routing, blue/green switching, shadow mirroring and a feature-flag store with per-tenant overrides, plus a canary analysis that compares error rate and p95 latency between versions and decides *promote*, *hold* or *rollback*. Tests check traffic shares, stickiness, the switch, the flag rules and the analysis decisions on simulated metrics.

## Exercises

1. Automate a canary schedule (1 % → 10 % → 50 % → 100 %) that advances only after a healthy analysis.
2. Add a quality metric (thumbs-down rate) to the canary analysis with a minimum sample size.

## Run it

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-deployment-strategies
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Continuous Delivery (2010)
