# Production monitoring and alerts

Module 21 · Deployment, MLOps & LLMOps · lesson 10 of 10

**Goal.** SLO alert rules, dashboards as code and an incident runbook.

## Knowing before your users tell you

**Prometheus** (alerting rules since its public release in 2015) scrapes metrics from services and evaluates **alert rules** written in PromQL. Good alerting is about **symptoms users feel**, tied to SLOs, not every internal blip.
