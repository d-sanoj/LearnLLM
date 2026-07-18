# Authorization Code flow with PKCE

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 5 of 10

**Goal.** PKCE verifier and challenge, redirect handling and state; full flow simulated in tests.

## The authorization code flow with PKCE

**PKCE** (Proof Key for Code Exchange, RFC 7636, September 2015) protects the authorization code from interception, which matters most for public clients that cannot hold a secret.

1. The client creates a random **code verifier** (43–128 characters) and derives the **code challenge** `BASE64URL(SHA256(verifier))` (method `S256`).
2. It sends the user to `/authorize` with `code_challenge`, `code_challenge_method=S256`, a random **state** value and an exact `redirect_uri`.
3. After login and consent, the server redirects to `redirect_uri?code=...&state=...`. The client checks that `state` matches what it sent (CSRF protection).
4. The client posts the `code` **and the verifier** to `/token`. The server recomputes the challenge and issues tokens only if it matches. An attacker who stole the code does not have the verifier.

Server-side rules: codes are single-use and short-lived (about a minute), the `redirect_uri` must match the registered one exactly, and the plain challenge method should be refused.

**About OAuth 2.1.** OAuth 2.1 consolidates current best practice (PKCE for all clients, no implicit or password grants). In the sources used for this course it is **still an IETF draft**, not a final standard, so cite RFC 6749 + RFC 7636 + the security BCP for requirements.

## Code

`pkce.py` generates verifiers and challenges (checked against the RFC 7636 Appendix B test vector, and against Authlib's helper), and simulates the whole flow with an in-memory authorization server: authorize, redirect, state check, code exchange. Tests cover the happy path and the attacks: wrong verifier, code reuse, redirect mismatch, state mismatch and expired code.

## Exercises

1. Add a `nonce` parameter in preparation for OpenID Connect.
2. Bind issued tokens to the client id and check it at the token endpoint.

## Run it

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-auth-code-pkce
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- PKCE RFC 7636 (Sep 2015)
- Care: OAuth 2.1 is still a draft in the sources used: do not call it a final standard.
