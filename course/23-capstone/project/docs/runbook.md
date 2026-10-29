# Runbook: AI Support Platform

Owner: AI Support Platform team · Escalation: platform on-call, then the support lead for customer communication.
Dashboards: request rate, errors and latency per route (`sp_requests_total`, `sp_request_seconds`); LLM tokens per
tenant (`sp_llm_tokens_total`). After any page, write a postmortem using
`course/20-delivery-management/05-delivery-metrics-postmortems/postmortem_template.md`.

## Error budget burning fast (`/ask` 5xx)
- **Meaning:** more than 14x the allowed error rate for the 99.9 % SLO (NFR-3).
- **Check:** recent deploys (`kubectl rollout history deploy/support-platform`); pod restarts; provider status; logs
  filtered by `status>=500`.
- **Mitigate:** roll back the last release (`kubectl rollout undo deploy/support-platform`); if the provider is down,
  confirm the gateway falls back; scale up if pods are CPU-saturated.
- **Escalate:** after 15 minutes without improvement.

## High time to first token
- **Meaning:** p95 above 2 s (NFR-1).
- **Check:** provider latency; HPA at max replicas; cache hit rate dropping after an ingestion.
- **Mitigate:** raise HPA max; route the tenant to the smaller model; reduce retrieval `candidates`.

## Fallback rate high
- **Meaning:** the primary provider is failing or rate-limiting us.
- **Check:** provider status page; 429s in logs; tenant spikes.
- **Mitigate:** lower per-tenant rate limits for the spiking tenant; request a quota increase.

## Tenant budget exhausted
- **Meaning:** a tenant hit its daily LLM budget; its users now get errors from `/ask`.
- **Check:** whether usage is legitimate (launch, campaign) or abusive (scripted traffic).
- **Mitigate:** agree a temporary budget increase with the support lead, or block the abusive client.

## Ingestion jobs in the dead-letter list
- **Meaning:** documents failed ingestion repeatedly; answers may be stale.
- **Check:** the job's `error` field; malformed documents are permanent failures.
- **Mitigate:** fix the document and re-submit with a new idempotency key.

## Suspected prompt injection or data exposure
- **Meaning:** spike in rejected questions, or a report of another customer's data in an answer.
- **Mitigate:** treat as a security incident: preserve logs, disable the affected tool or document, notify security
  and follow the incident process. Do not discuss details in public channels.
