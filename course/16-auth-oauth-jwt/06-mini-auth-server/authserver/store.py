"""In-memory state for the mini authorization server."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

import jwt
from authlib.common.security import generate_token
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm

ISSUER = "http://auth.local"


@dataclass
class RegisteredClient:
    client_id: str
    redirect_uris: tuple[str, ...]
    scopes: frozenset[str]
    secret: str | None = None  # None for public clients


@dataclass
class Store:
    clients: dict[str, RegisteredClient] = field(default_factory=dict)
    codes: dict[str, dict[str, Any]] = field(default_factory=dict)
    refresh: dict[str, dict[str, Any]] = field(default_factory=dict)
    used_refresh: set[str] = field(default_factory=set)
    kid: str = "k1"
    key: rsa.RSAPrivateKey = field(
        default_factory=lambda: rsa.generate_private_key(public_exponent=65537, key_size=2048)
    )
    access_ttl: int = 300

    def jwks(self) -> dict[str, Any]:
        jwk = RSAAlgorithm.to_jwk(self.key.public_key(), as_dict=True)
        return {"keys": [{**jwk, "kid": self.kid, "use": "sig", "alg": "RS256"}]}

    def access_token(self, sub: str, client_id: str, scope: str, aud: str = "learnllm-api") -> str:
        now = int(time.time())
        claims = {
            "iss": ISSUER,
            "sub": sub,
            "aud": aud,
            "client_id": client_id,
            "scope": scope,
            "iat": now,
            "exp": now + self.access_ttl,
            "jti": generate_token(16),
        }
        return jwt.encode(claims, self.key, algorithm="RS256", headers={"kid": self.kid})

    def new_refresh(self, sub: str, client_id: str, scope: str) -> str:
        token = generate_token(40)
        self.refresh[token] = {"sub": sub, "client_id": client_id, "scope": scope}
        return token
