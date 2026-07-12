# Threat model: chat API with tools

System: clients call `POST /chat` with an API key or bearer token. The service calls an LLM provider and may invoke tools (`search_docs`, `create_ticket`). Usage is billed per token.

| STRIDE | Threat | Mitigation |
|---|---|---|
| Spoofing | Stolen API key used by an attacker | Short-lived tokens, key rotation, IP or client binding, anomaly alerts |
| Tampering | Client edits its own claims (role, tenant) | Signed tokens verified server-side; never trust client-sent roles |
| Repudiation | User denies having triggered an expensive run | Audit log with principal, request id, tool calls and token counts |
| Information disclosure | Model retrieves another tenant's documents | Tenant filter enforced in retrieval, not in the prompt |
| Denial of service | Very long prompts or loops burn budget | Input limits, rate limits, per-tenant spend caps |
| Elevation of privilege | Prompt injection asks the model to call `create_ticket` as admin | Tools run with the end user's scopes; confirmation for side effects |

Rule of thumb: the model is an untrusted component. Authorization decisions happen in code, before and after every tool call.
