# Authentication vs authorization

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 1 of 10

**Goal.** Identity, sessions vs tokens, threat model of an LLM API and who may call what.

## Two different questions

- **Authentication (AuthN):** *who is calling?* A password, a passkey, an OAuth access token or an API key proves an identity.
- **Authorization (AuthZ):** *what may this caller do?* Roles, scopes, ownership and tenant rules decide whether an authenticated identity can perform an action on a resource.

HTTP mirrors this split: **401 Unauthorized** means "I don't know who you are" (missing or invalid credentials, send `WWW-Authenticate`), **403 Forbidden** means "I know who you are and you may not do this".

## Sessions vs tokens

| | Server session | Self-contained token (JWT) |
|---|---|---|
| State | Session id → server-side record | Claims inside the signed token |
| Revocation | Delete the record | Hard: wait for expiry, or keep a deny list |
| Scaling | Shared session store | Any server with the public key can verify |
| Typical use | Browser apps (cookie) | APIs, service-to-service |

## Threat model for an LLM API

`threat_model.md` applies **STRIDE** (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) to a chat API with tools. LLM-specific twists: prompt injection can try to make the model call tools with the *user's* privileges, and per-token billing makes stolen keys expensive.

## Code

`auth_basics.py` models principals, a permission table (role-based access control, RBAC) and a `check` function that returns the right HTTP status for unauthenticated, forbidden and allowed requests.

## Exercises

1. Add an `auditor` role that can read usage but not chat.
2. Extend the threat model with one more tool and its abuse cases.

## Run it

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-authn-vs-authz
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- RBAC (ANSI standard, 2004), STRIDE (1999)
