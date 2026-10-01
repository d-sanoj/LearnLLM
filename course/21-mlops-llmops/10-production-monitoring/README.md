# Production monitoring and alerts

Module 21 · Deployment, MLOps & LLMOps · lesson 10 of 10

**Goal.** SLO alert rules, dashboards as code and an incident runbook.

## Knowing before your users tell you

**Prometheus** (alerting rules since its public release in 2015) scrapes metrics from services and evaluates **alert rules** written in PromQL. Good alerting is about **symptoms users feel**, tied to SLOs, not every internal blip.

**SLO burn-rate alerts** (from the Google SRE workbook): instead of alerting when the error rate crosses a fixed line, alert when the **error budget is being consumed too fast**. With a 99.9 % SLO (0.1 % budget), a burn rate of 14.4 sustained for 1 hour consumes 2 % of a 30-day budget; pairing a long window (1 h) with a short window (5 min) makes alerts both significant and quick to reset.

LLM-specific signals to monitor and alert on:

- Provider error and rate-limit share, fallback activation rate.
- Latency: time to first token and total, per model.
- **Cost per hour** against budget.
- **Quality proxies:** share of responses failing schema validation, refusal rate, thumbs-down rate, groundedness on a live sample scored offline.
- Safety: guardrail block rate spikes (could be an attack, or a broken guardrail).

**Dashboards as code** keep panels in the repository next to the alerts. Every alert should link a **runbook** (module 20) with the first steps.

`alerts.yaml` is a Prometheus rules file for the triage service. Services expose metrics with `prometheus-client` (counters, histograms).

## Code

`validate_alerts.py` validates the rules file offline (required fields, durations, severity labels, runbook links, burn-rate pairs with matching SLO) and computes burn rates and budget consumption. It also shows instrumentation with `prometheus-client`: a request counter and latency histogram exported in the text format Prometheus scrapes. Tests check the real rules, broken rules, the burn-rate arithmetic and the exported metrics.

## Exercises

1. Add an alert for cost per hour above 150 % of the daily budget's hourly share.
2. Write a Grafana dashboard JSON with panels for TTFT p95, fallback rate and cost per hour.

## Run it

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 10-production-monitoring
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Prometheus alerting (2015)
