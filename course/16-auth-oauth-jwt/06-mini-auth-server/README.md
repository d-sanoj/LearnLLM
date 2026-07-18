# Build a mini authorization server

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 6 of 10

**Goal.** Local issuer with authorize, token and JWKS endpoints built with Authlib and FastAPI.

## A local identity provider

To test OAuth end to end without a cloud account, this lesson builds a small **authorization server** that runs in-process:

| Endpoint | Purpose |
|---|---|
| `GET /authorize` | Validate client, redirect URI and PKCE challenge; issue a one-time code (login is simulated with a `login_hint`) |
| `POST /token` | `authorization_code` (with PKCE verifier), `refresh_token` (rotated on use) and `client_credentials` grants |
| `GET /.well-known/jwks.json` | Public keys so resource servers can verify tokens |

Access tokens are **RS256 JWTs** signed with a private key that never leaves the server; resource servers only need the JWKS. Refresh tokens are opaque random strings stored server-side, rotated on every use, so a replayed old refresh token is detected and rejected.

**Authlib** (first released in 2017) provides the OAuth building blocks used here: secure random token generation and the RFC 7636 S256 challenge. Authlib's full server classes target Flask and Django, so the FastAPI routes are written directly, which also keeps every step visible. The token endpoint parses `application/x-www-form-urlencoded` bodies itself, as RFC 6749 requires that encoding.

This is a teaching server: no real login UI, consent screen, persistence or rate limiting. Use a maintained provider (Keycloak, Auth0, Entra ID, Cognito, …) in production.

## Code

`authserver/store.py` holds clients, codes, refresh tokens and the signing key. `authserver/app.py` exposes the endpoints. Tests drive a complete authorization code + PKCE flow with FastAPI's `TestClient`, verify the access token against the JWKS, rotate a refresh token and detect its reuse, and run the client credentials grant.

## Exercises

1. Add token revocation (`POST /revoke`, RFC 7009).
2. Add an `introspect` endpoint (RFC 7662) for opaque tokens.

## Run it

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-mini-auth-server
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Authlib (2017)
