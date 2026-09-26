# Production monitoring and alerts

Module 21 · Deployment, MLOps & LLMOps · lesson 10 of 10

**Goal.** SLO alert rules, dashboards as code and an incident runbook.

## Knowing before your users tell you

**Prometheus** (alerting rules since its public release in 2015) scrapes metrics from services and evaluates **alert rules** written in PromQL. Good alerting is about **symptoms users feel**, tied to SLOs, not every internal blip.

**SLO burn-rate alerts** (from the Google SRE workbook): instead of alerting when the error rate crosses a fixed line, alert when the **error budget is being consumed too fast**. With a 99.9 % SLO (0.1 % budget), a burn rate of 14.4 sustained for 1 hour consumes 2 % of a 30-day budget; pairing a long window (1 h) with a short window (5 min) makes alerts both significant and quick to reset.

LLM-specific signals to monitor and alert on:
