# Protect FastAPI endpoints

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 8 of 10

**Goal.** Bearer verification via JWKS, scope dependencies, 401 vs 403.

## A resource server in FastAPI

The API side of OAuth: accept `Authorization: Bearer <JWT>`, verify it, and enforce scopes per route.

- **Verification:** signature against the issuer's **JWKS** (selected by `kid`), pinned algorithm, `iss`, `aud`, `exp`.
- **401 vs 403:** missing, malformed, expired or badly signed token → **401** with `WWW-Authenticate: Bearer error="invalid_token"`; valid token without the needed scope → **403** with `error="insufficient_scope"` (RFC 6750 §3.1).
- **Dependencies:** FastAPI's security utilities (since 2019) let a route declare `Depends(require_scopes("chat:write"))`, and the requirement shows up in the OpenAPI docs.
- **Ownership:** scopes say *what kind* of action; the route still checks *which* resource (a user may only read their own conversations).

## Code

`api/security.py` holds a `TokenVerifier` (JWKS dict injected, so tests need no network) and `require_scopes`, built on `HTTPBearer(auto_error=False)` so the 401 response is ours. `api/app.py` defines routes for reading and writing conversations with an ownership check. Tests mint tokens with a local key and cover every status code.

## Exercises

1. Accept tokens from two issuers (staff IdP and customer IdP) with different audiences.
2. Return the required scope in the `WWW-Authenticate` header.

## Run it

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-protect-fastapi
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- FastAPI security utilities (2019)
