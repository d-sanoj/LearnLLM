"""Issue and verify JWTs safely with PyJWT."""

from __future__ import annotations

import time
from typing import Any

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

ISSUER = "https://auth.example.test"
AUDIENCE = "learnllm-api"


def rsa_keypair() -> tuple[bytes, bytes]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private = key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    )
    public = key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return private, public


def issue(
    key: str | bytes, alg: str, sub: str, ttl: int = 300, aud: str = AUDIENCE, **extra: Any
) -> str:
    now = int(time.time())
    claims = {
        "iss": ISSUER,
        "sub": sub,
        "aud": aud,
        "iat": now,
        "nbf": now,
        "exp": now + ttl,
        **extra,
    }
    return jwt.encode(claims, key, algorithm=alg, headers={"kid": "key-1"})


def verify(token: str, key: str | bytes, alg: str) -> dict[str, Any]:
    """Pinned to exactly one algorithm; requires the registered claims."""
    return jwt.decode(
        token,
        key,
        algorithms=[alg],
        audience=AUDIENCE,
        issuer=ISSUER,
        leeway=10,
        options={"require": ["exp", "iat", "nbf", "iss", "aud", "sub"]},
    )


def peek(token: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """Unverified header and payload: for debugging only, never for decisions."""
    return jwt.get_unverified_header(token), jwt.decode(token, options={"verify_signature": False})
