# JWT anatomy and pitfalls

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 3 of 10

**Goal.** Header, claims, signatures, HS256 vs RS256; reject alg=none and expired tokens.

## What is inside a JWT

A JSON Web Token (RFC 7519, May 2015) is three base64url parts joined by dots: `header.payload.signature`.

- **Header:** `{"alg": "RS256", "typ": "JWT", "kid": "key-1"}`.
- **Payload (claims):** registered claims `iss` (issuer), `sub` (subject), `aud` (audience), `exp` (expiry), `iat`, `nbf`, `jti`, plus your own (`scope`, `tenant`).
- **Signature:** over `header.payload` with the algorithm in the header.

The payload is **encoded, not encrypted**: anyone can read it. Do not put secrets in it.

| | HS256 | RS256 / ES256 |
|---|---|---|
| Key | One shared secret | Private key signs, public key verifies |
| Who can verify | Anyone holding the secret (who can also forge) | Anyone with the public key (cannot forge) |
| Use | Single service | Identity providers, many verifying services |

## Verification rules (RFC 8725, JWT best current practice)

- **Pin the algorithms** you accept. Never accept `alg: none`, and never let a token switch you from RS256 to HS256 (the classic "public key used as HMAC secret" attack).
- Check `exp`, `nbf`, `iss` and `aud` every time, with a small leeway for clock skew.
- Use the `kid` only to select among keys you already trust.

## Code

`jwt_tools.py` wraps PyJWT: issue HS256 and RS256 tokens, decode with pinned algorithms and required claims, and a `peek` helper that shows the unverified contents for debugging. Tests forge an `alg=none` token and an algorithm-confusion token and check both are rejected, along with expired and wrong-audience tokens.

## Exercises

1. Add ES256 support and compare token lengths.
2. Write a test that a token with `nbf` in the future is rejected.

## Run it

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-jwt-anatomy
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- JWT RFC 7519 (May 2015), JWT BCP RFC 8725 (Feb 2020)
