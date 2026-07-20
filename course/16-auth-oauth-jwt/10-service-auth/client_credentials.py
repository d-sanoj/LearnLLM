"""Client credentials with caching, RFC 8693 token exchange, mTLS binding and API keys."""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import hmac
import secrets
import time
from collections.abc import Callable
from typing import Any

import jwt
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

SECRET = "issuer-signing-secret-at-least-32-bytes!"
ISS = "http://auth.local"


class Issuer:
    def __init__(
        self, clients: dict[str, tuple[str, set[str]]], clock: Callable[[], float] = time.time
    ) -> None:
        self.clients, self.clock, self.issued = clients, clock, 0

    def _sign(self, claims: dict[str, Any], ttl: int) -> str:
        now = int(self.clock())
        self.issued += 1
        return jwt.encode(
            {"iss": ISS, "iat": now, "exp": now + ttl, **claims}, SECRET, algorithm="HS256"
        )

    def client_credentials(
        self, client_id: str, secret: str, scope: set[str], ttl: int = 300
    ) -> dict[str, Any]:
        expected, allowed = self.clients[client_id]
        if not hmac.compare_digest(secret, expected):
            raise PermissionError("invalid_client")
        granted = scope & allowed
        token = self._sign(
            {"sub": client_id, "aud": "gateway", "scope": " ".join(sorted(granted))}, ttl
        )
        return {"access_token": token, "expires_in": ttl}

    def exchange(self, subject_token: str, actor: str, audience: str, scope: set[str]) -> str:
        claims = decode(subject_token, aud=None)
        have = set(claims.get("scope", "").split())
        if not scope <= have:
            raise PermissionError("invalid_scope: exchange may only reduce scopes")
        return self._sign(
            {
                "sub": claims["sub"],
                "aud": audience,
                "scope": " ".join(sorted(scope)),
                "act": {"sub": actor},
            },
            ttl=120,
        )


def decode(token: str, aud: str | None) -> dict[str, Any]:
    opts: Any = {} if aud else {"verify_aud": False}
    return jwt.decode(token, SECRET, algorithms=["HS256"], audience=aud, issuer=ISS, options=opts)
