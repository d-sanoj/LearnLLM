"""Bearer token verification against a JWKS, and scope dependencies."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Any

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer(auto_error=False)


@dataclass
class User:
    sub: str
    scopes: frozenset[str]
    tenant: str | None = None


class TokenVerifier:
    def __init__(self, jwks: dict[str, Any], issuer: str, audience: str) -> None:
        self.keys = jwt.PyJWKSet.from_dict(jwks)
        self.issuer, self.audience = issuer, audience

    def verify(self, token: str) -> User:
        kid = str(jwt.get_unverified_header(token).get("kid", ""))
        claims = jwt.decode(
            token,
            self.keys[kid].key,
            algorithms=["RS256"],
            audience=self.audience,
            issuer=self.issuer,
            leeway=10,
            options={"require": ["exp", "sub"]},
        )
        return User(claims["sub"], frozenset(claims.get("scope", "").split()), claims.get("tenant"))


def unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        401,
        detail,
        headers={"WWW-Authenticate": f'Bearer error="invalid_token", error_description="{detail}"'},
    )


def current_user(
    request: Request, creds: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]
) -> User:
    if creds is None:
        raise HTTPException(401, "missing bearer token", headers={"WWW-Authenticate": "Bearer"})
    verifier: TokenVerifier = request.app.state.verifier
    try:
        return verifier.verify(creds.credentials)
    except (jwt.InvalidTokenError, KeyError) as exc:
        raise unauthorized(type(exc).__name__) from exc


def require_scopes(*needed: str) -> Callable[..., User]:
    def dependency(user: Annotated[User, Depends(current_user)]) -> User:
        missing = set(needed) - user.scopes
        if missing:
            raise HTTPException(
                403,
                f"missing scope: {' '.join(sorted(missing))}",
                headers={"WWW-Authenticate": 'Bearer error="insufficient_scope"'},
            )
        return user

    return dependency
