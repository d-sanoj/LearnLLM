"""A tiny OIDC provider (discovery, JWKS, ID tokens, key rotation) and an ID token validator."""

from __future__ import annotations

import time
from typing import Any

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm


class Provider:
    def __init__(self, issuer: str = "http://idp.local") -> None:
        self.issuer = issuer
        self.keys: dict[str, rsa.RSAPrivateKey] = {}
        self.active = ""
        self.rotate()

    def rotate(self) -> str:
        kid = f"k{len(self.keys) + 1}"
        self.keys[kid] = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.active = kid
        return kid

    def retire(self, kid: str) -> None:
        if kid == self.active:
            raise ValueError("cannot retire the active signing key")
        del self.keys[kid]

    def discovery(self) -> dict[str, Any]:
        return {
            "issuer": self.issuer,
            "authorization_endpoint": f"{self.issuer}/authorize",
            "token_endpoint": f"{self.issuer}/token",
            "jwks_uri": f"{self.issuer}/.well-known/jwks.json",
            "response_types_supported": ["code"],
            "subject_types_supported": ["public"],
            "id_token_signing_alg_values_supported": ["RS256"],
            "scopes_supported": ["openid", "profile", "email"],
        }

    def jwks(self) -> dict[str, Any]:
        keys = []
        for kid, key in self.keys.items():
            jwk = RSAAlgorithm.to_jwk(key.public_key(), as_dict=True)
            keys.append({**jwk, "kid": kid, "use": "sig", "alg": "RS256"})
        return {"keys": keys}

    def id_token(self, sub: str, client_id: str, nonce: str, ttl: int = 300, **profile: Any) -> str:
        now = int(time.time())
        claims = {
            "iss": self.issuer,
            "sub": sub,
            "aud": client_id,
            "iat": now,
            "auth_time": now,
            "exp": now + ttl,
            "nonce": nonce,
            **profile,
        }
        return jwt.encode(
            claims, self.keys[self.active], algorithm="RS256", headers={"kid": self.active}
        )


def validate_id_token(
    token: str, discovery: dict[str, Any], jwks: dict[str, Any], client_id: str, nonce: str
) -> dict[str, Any]:
    kid = str(jwt.get_unverified_header(token).get("kid", ""))
    keyset = jwt.PyJWKSet.from_dict(jwks)
    try:
        key = keyset[kid]
    except KeyError as exc:
        raise jwt.InvalidTokenError(f"unknown kid {kid!r}: refetch JWKS") from exc
    claims = jwt.decode(
        token,
        key.key,
        algorithms=discovery["id_token_signing_alg_values_supported"],
        audience=client_id,
        issuer=discovery["issuer"],
        leeway=10,
        options={"require": ["iss", "sub", "aud", "exp", "iat", "nonce"]},
    )
    if claims["nonce"] != nonce:
        raise jwt.InvalidTokenError("nonce mismatch")
    return claims
