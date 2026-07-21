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


class CachingClient:
    def __init__(
        self, issuer: Issuer, client_id: str, secret: str, scope: set[str], skew: int = 30
    ) -> None:
        self.issuer, self.client_id, self.secret, self.scope, self.skew = (
            issuer,
            client_id,
            secret,
            scope,
            skew,
        )
        self._token: str | None = None
        self._expires = 0.0

    def token(self) -> str:
        if self._token is None or self.issuer.clock() >= self._expires - self.skew:
            r = self.issuer.client_credentials(self.client_id, self.secret, self.scope)
            self._token, self._expires = r["access_token"], self.issuer.clock() + r["expires_in"]
        return self._token


def self_signed_cert(name: str) -> x509.Certificate:
    key = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)])
    now = dt.datetime.now(dt.UTC)
    return (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now)
        .not_valid_after(now + dt.timedelta(days=1))
        .sign(key, hashes.SHA256())
    )


def thumbprint(cert: x509.Certificate) -> str:
    der = cert.public_bytes(serialization.Encoding.DER)
    return base64.urlsafe_b64encode(hashlib.sha256(der).digest()).rstrip(b"=").decode()


def check_binding(claims: dict[str, Any], presented: x509.Certificate) -> bool:
    expected = claims.get("cnf", {}).get("x5t#S256")
    return expected is not None and hmac.compare_digest(expected, thumbprint(presented))


class ApiKeys:
    PREFIX = "lllm_"

    def __init__(self) -> None:
        self.records: dict[str, dict[str, Any]] = {}  # key id -> {salt, hash, scopes}

    def create(self, scopes: set[str]) -> str:
        key_id, secret = secrets.token_hex(4), secrets.token_hex(24)
        salt = secrets.token_bytes(16)
        digest = hashlib.sha256(salt + secret.encode()).hexdigest()
        self.records[key_id] = {"salt": salt, "hash": digest, "scopes": scopes}
        return f"{self.PREFIX}{key_id}_{secret}"  # shown once

    def check(self, key: str, scope: str) -> bool:
        if not key.startswith(self.PREFIX):
            return False
        key_id, _, secret = key[len(self.PREFIX) :].partition("_")
        rec = self.records.get(key_id)
        if rec is None:
            return False
        digest = hashlib.sha256(rec["salt"] + secret.encode()).hexdigest()
        return hmac.compare_digest(digest, rec["hash"]) and scope in rec["scopes"]
