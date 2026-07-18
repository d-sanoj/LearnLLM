# OpenID Connect and ID tokens

Module 16 · AuthN/AuthZ: OAuth2, OIDC & JWT · lesson 7 of 10

**Goal.** Discovery document, ID token claims, JWKS key rotation and nonce validation.

## Identity on top of OAuth

OAuth gives a client an *access token for an API*; it says nothing reliable about who the user is. **OpenID Connect** (OIDC Core 1.0, February 2014) adds an **ID token**: a JWT for the client itself, describing the authentication event.

**ID token claims:** `iss`, `sub` (stable user id), `aud` (= the client id), `exp`, `iat`, `auth_time`, `nonce`, and optional profile claims (`email`, `name`).

**Client validation checklist:**
