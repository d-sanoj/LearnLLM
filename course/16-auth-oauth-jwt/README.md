# 16 · AuthN/AuthZ: OAuth2, OIDC & JWT

Identity and access for AI services, with a local mini identity provider so everything runs offline.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-07-09T17:56:08Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Authentication vs authorization](01-authn-vs-authz/) | RBAC (ANSI standard, 2004), STRIDE (1999) |
| 02 | [Passwords done right](02-password-hashing/) | Argon2 (PHC winner, 2015), RFC 9106 (Sep 2021) |
| 03 | [JWT anatomy and pitfalls](03-jwt-anatomy/) | JWT RFC 7519 (May 2015), JWT BCP RFC 8725 (Feb 2020) |
| 04 | [The OAuth 2.0 framework](04-oauth2-framework/) | OAuth 2.0 RFC 6749 and RFC 6750 (Oct 2012) |
| 05 | [Authorization Code flow with PKCE](05-auth-code-pkce/) | PKCE RFC 7636 (Sep 2015) |
| 06 | [Build a mini authorization server](06-mini-auth-server/) | Authlib (2017) |
| 07 | [OpenID Connect and ID tokens](07-oidc-id-tokens/) | OIDC Core 1.0 (Feb 2014), JWK RFC 7517 (May 2015) |
| 08 | [Protect FastAPI endpoints](08-protect-fastapi/) | FastAPI security utilities (2019) |
| 09 | [RBAC, ABAC and multi-tenancy](09-authorization-models/) | RBAC (2004), ABAC (NIST, 2014), OPA (2016) |
| 10 | [Service-to-service and tool auth](10-service-auth/) | RFC 8693 (Jan 2020), RFC 8705 (Feb 2020) |
