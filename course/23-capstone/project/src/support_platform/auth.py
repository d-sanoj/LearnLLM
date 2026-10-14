"""OIDC-style authentication: a mini provider for dev/tests, token verification and scopes."""

from __future__ import annotations

import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Annotated, Any

import jwt
from authlib.oauth2.rfc7636 import create_s256_code_challenge
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import Depends, HTTPException, Request

ROLE_SCOPES: dict[str, set[str]] = {
    "customer": {"ask", "tickets:create", "tickets:read:own"},
    "agent": {"ask", "tickets:create", "tickets:read:own", "tickets:read", "tickets:update"},
    "admin": {
        "ask",
        "tickets:create",
        "tickets:read:own",
        "tickets:read",
        "tickets:update",
        "docs:write",
        "admin",
    },
}


@dataclass(frozen=True)
class Principal:
    sub: str
    tenant: str
    role: str
    scopes: frozenset[str]
    email: str = ""


@dataclass
class _PendingCode:
    client_id: str
    redirect_uri: str
    challenge: str
    claims: dict[str, Any]
    expires: float


@dataclass
class MiniProvider:
    """Development identity provider: authorization code + PKCE, RS256 tokens, JWKS."""

    issuer: str = "http://localhost:9000"
    audience: str = "support-platform"
    ttl: int = 900
    clock: Callable[[], float] = time.time
    _keys: dict[str, rsa.RSAPrivateKey] = field(default_factory=dict)
    _active: str = ""
    _codes: dict[str, _PendingCode] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.rotate_key()

    def rotate_key(self, keep_old: bool = True) -> str:
        kid = f"key-{len(self._keys) + 1}"
        if not keep_old:
            self._keys.clear()
        self._keys[kid] = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self._active = kid
        return kid

    def jwks(self) -> dict[str, Any]:
        keys = []
        for kid, key in self._keys.items():
            jwk: dict[str, Any] = jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key(), as_dict=True)
            keys.append({**jwk, "kid": kid, "use": "sig", "alg": "RS256"})
        return {"keys": keys}

    def issue(
        self, sub: str, tenant: str, role: str, email: str = "", ttl: int | None = None
    ) -> str:
        now = int(self.clock())
        claims = {
            "iss": self.issuer,
            "aud": self.audience,
            "sub": sub,
            "iat": now,
            "exp": now + (ttl or self.ttl),
            "tenant": tenant,
            "role": role,
            "email": email,
            "scope": " ".join(sorted(ROLE_SCOPES[role])),
        }
        return jwt.encode(
            claims, self._keys[self._active], algorithm="RS256", headers={"kid": self._active}
        )

    def authorize(
        self, client_id: str, redirect_uri: str, code_challenge: str, user: dict[str, str]
    ) -> str:
        code = secrets.token_urlsafe(24)
        self._codes[code] = _PendingCode(
            client_id, redirect_uri, code_challenge, user, self.clock() + 60
        )
        return code

    def token(
        self, code: str, client_id: str, redirect_uri: str, code_verifier: str
    ) -> dict[str, Any]:
        pending = self._codes.pop(code, None)  # single use
        if pending is None or pending.expires < self.clock():
            raise PermissionError("invalid or expired code")
        if (pending.client_id, pending.redirect_uri) != (client_id, redirect_uri):
            raise PermissionError("client mismatch")
        if create_s256_code_challenge(code_verifier) != pending.challenge:
            raise PermissionError("PKCE verification failed")
        u = pending.claims
        return {
            "access_token": self.issue(u["sub"], u["tenant"], u["role"], u.get("email", "")),
            "token_type": "Bearer",
            "expires_in": self.ttl,
        }


def pkce_pair() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(48)
    return verifier, create_s256_code_challenge(verifier)


class TokenVerifier:
    def __init__(self, jwks: dict[str, Any], issuer: str, audience: str, leeway: int = 30) -> None:
        self.keys = {k["kid"]: jwt.PyJWK(k) for k in jwks["keys"]}
        self.issuer, self.audience, self.leeway = issuer, audience, leeway

    def verify(self, token: str) -> Principal:
        try:
            kid = jwt.get_unverified_header(token).get("kid")
            if kid not in self.keys:
                raise PermissionError("unknown signing key")
            claims = jwt.decode(
                token,
                self.keys[kid],
                algorithms=["RS256"],
                audience=self.audience,
                issuer=self.issuer,
                leeway=self.leeway,
                options={"require": ["exp", "iat", "iss", "aud", "sub"]},
            )
        except jwt.PyJWTError as exc:
            raise PermissionError(str(exc)) from exc
        role = claims.get("role", "customer")
        granted = set(claims.get("scope", "").split()) & ROLE_SCOPES.get(role, set())
        return Principal(
            claims["sub"], claims["tenant"], role, frozenset(granted), claims.get("email", "")
        )


def get_principal(request: Request) -> Principal:
    header = request.headers.get("authorization", "")
    if not header.lower().startswith("bearer "):
        raise HTTPException(401, "missing bearer token", headers={"WWW-Authenticate": "Bearer"})
    verifier: TokenVerifier = request.app.state.verifier
    try:
        return verifier.verify(header[7:])
    except PermissionError as exc:
        raise HTTPException(
            401, f"invalid token: {exc}", headers={"WWW-Authenticate": "Bearer"}
        ) from exc


def require_scopes(*needed: str) -> Callable[[Principal], Principal]:
    def dependency(principal: Annotated[Principal, Depends(get_principal)]) -> Principal:
        missing = set(needed) - principal.scopes
        if missing:
            raise HTTPException(403, f"missing scopes: {sorted(missing)}")
        return principal

    return dependency
