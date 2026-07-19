# OpenID Connect and ID tokens

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 7 of 10

**Goal.** Discovery document, ID token claims, JWKS key rotation and nonce validation.

## Identity on top of OAuth

OAuth gives a client an *access token for an API*; it says nothing reliable about who the user is. **OpenID Connect** (OIDC Core 1.0, February 2014) adds an **ID token**: a JWT for the client itself, describing the authentication event.

**ID token claims:** `iss`, `sub` (stable user id), `aud` (= the client id), `exp`, `iat`, `auth_time`, `nonce`, and optional profile claims (`email`, `name`).

**Client validation checklist:**

1. Signature with a key from the provider's JWKS (selected by `kid`), algorithm pinned.
2. `iss` equals the discovered issuer; `aud` contains your client id.
3. `exp` in the future (with small leeway).
4. `nonce` equals the value you put in the authorization request: this stops replay of an ID token into a new login.

**Discovery.** Providers publish `/.well-known/openid-configuration` with the issuer, endpoints, `jwks_uri` and supported algorithms, so clients configure themselves from one URL.

**Key rotation** (JWK format, RFC 7517, May 2015): the provider adds a new key to the JWKS, starts signing with it, and keeps the old public key published until every token it signed has expired. Clients should refetch the JWKS when they see an unknown `kid` (with a rate limit).

## Code

`oidc.py` contains a `Provider` that publishes a discovery document and a JWKS, issues ID tokens and rotates keys, and a `validate_id_token` function implementing the checklist. Tests cover the happy path, wrong nonce, wrong audience, expiry, and rotation: tokens signed with the old key stay valid while the key is published and fail once it is retired.

## Exercises

1. Add `at_hash` validation linking the ID token to an access token.
2. Cache the JWKS and refetch only on an unknown `kid`.

## Run it

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-oidc-id-tokens
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- OIDC Core 1.0 (Feb 2014), JWK RFC 7517 (May 2015)
