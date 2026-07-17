# The OAuth 2.0 framework

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 4 of 10

**Goal.** Roles, grants, scopes and bearer tokens; choose the right grant for each client type.

## Delegated access

**OAuth 2.0** (RFC 6749, with bearer token usage in RFC 6750, both October 2012) lets a user grant an application limited access to an API without giving it their password.

**Roles:**

- **Resource owner:** the user.
- **Client:** the application wanting access.
- **Authorization server:** authenticates the user and issues tokens.
- **Resource server:** the API that accepts access tokens.

**Grants** (ways to obtain a token):

| Grant | Use it for |
|---|---|
| Authorization code + PKCE | Web apps, single-page apps, mobile and desktop apps acting for a user |
| Client credentials | Machine-to-machine: no user involved |
| Device authorization (RFC 8628) | TVs and CLIs without a convenient browser |
| Refresh token | Getting a new access token without asking the user again |
| ~~Implicit~~, ~~password~~ | Legacy; discouraged by the OAuth 2.0 Security Best Current Practice |

**Scopes** name what is being granted (`chat:write`, `docs:read`). **Bearer tokens** are sent as `Authorization: Bearer <token>`; anyone holding one can use it, so they must be short-lived and sent only over TLS.

**Public vs confidential clients:** a confidential client (server-side) can keep a secret; a public client (browser app, mobile app) cannot, which is why PKCE matters.

`oauth_roles.md` walks through a concrete example with each role named.

## Code

`flows_table.py` encodes the decision table above as a function `choose_grant(client)` and validates scope requests. Tests cover each client type and reject legacy grants.

## Exercises

1. Add a "browser extension" client type and decide its grant.
2. Implement scope downscoping: a refresh may request fewer scopes, never more.

## Run it

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-oauth2-framework
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- OAuth 2.0 RFC 6749 and RFC 6750 (Oct 2012)
