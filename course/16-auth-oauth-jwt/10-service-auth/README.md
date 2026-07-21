# Service-to-service and tool auth

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 10 of 10

**Goal.** Client credentials, token exchange, mTLS concepts, API keys and scoping tool calls.

## When the caller is a program

AI systems are full of machine-to-machine calls: a backend calling a model gateway, an agent calling tools, a batch job reading a vector store.

- **Client credentials grant:** the service authenticates with its own id and secret (or a signed assertion) and receives a short-lived access token. Cache it and refresh shortly before expiry instead of fetching one per request.
- **Token exchange** (RFC 8693, January 2020): trade a token for another one with a different audience or **fewer scopes**. An agent acting for a user can obtain a tool-specific token that carries the user as `sub` and itself in the `act` (actor) claim, so the tool sees both and grants only the user's rights.
- **Mutual TLS** (RFC 8705, February 2020): the client presents a certificate; tokens can be **bound** to it with a `cnf` claim holding the certificate's SHA-256 thumbprint (`x5t#S256`), so a stolen token is useless without the private key.
- **API keys:** simple, long-lived, easy to leak. Store only a hash, show the key once, give it a recognisable prefix (so secret scanners can find leaks), scope it and support rotation.

**Scoping tool calls.** Give each tool its own audience and minimal scopes, and have the agent exchange the user's token per tool. A prompt-injected agent then cannot do more than the user could.

## Code

`client_credentials.py` includes a token issuer, a caching client that refreshes before expiry, token exchange with downscoping and an `act` claim, certificate thumbprint binding with a self-signed certificate made by `cryptography`, and an API key manager that stores salted hashes. Tests cover each piece, including refusing to *upscope* during exchange.

## Exercises

1. Add a `may_act` claim so only approved agents can exchange tokens for a user.
2. Implement API key rotation with an overlap window.

## Run it

```bash
cd course/16-auth-oauth-jwt
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 10-service-auth
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- RFC 8693 (Jan 2020), RFC 8705 (Feb 2020)
