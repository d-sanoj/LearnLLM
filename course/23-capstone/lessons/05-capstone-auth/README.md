# Authentication and authorization

Module 23 · Capstone: AI Support Platform · lesson 5 of 22

**Goal.** OIDC login against the mini provider, JWT verification and role scopes.

## Who is calling, and what may they do?

Module 16 built OAuth 2.0, OIDC and JWT handling step by step. The capstone uses the same design in one module, `auth.py`:

- **MiniProvider:** a tiny in-process OpenID Connect provider for development and tests. It implements the **authorization code flow with PKCE** (RFC 7636; the S256 challenge is computed with Authlib's helper), issues **RS256-signed** access tokens and publishes its public keys as a **JWKS**. In production the platform points at a real identity provider instead; only the issuer URL and JWKS change.
- **TokenVerifier:** checks signature (key chosen by `kid`), issuer, audience, expiry and required claims, and turns a token into a `Principal` (subject, tenant, role, scopes).
- **Role scopes:** customers can `ask` and create or read their own tickets; agents can also read and update all tenant tickets; admins can also manage documents. Endpoints declare required scopes with a FastAPI dependency, `require_scopes("tickets:read")`, so authorisation is visible in the route signature (FR-5).

Tests cover the full login flow, tampered and expired tokens, wrong audience, unknown keys after **key rotation**, and scope checks through a small FastAPI app.

## Exercises

1. Add refresh tokens with rotation and reuse detection (module 16 lesson 06).
2. Cache the JWKS and refetch it when a token arrives with an unknown `kid`.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- OIDC, JWT (2014-15)
