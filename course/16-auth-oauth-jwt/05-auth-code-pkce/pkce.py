"""PKCE helpers and an in-memory simulation of the authorization code flow."""

from __future__ import annotations

import base64
import hashlib
import secrets
import time
from dataclasses import dataclass, field
from urllib.parse import parse_qs, urlencode, urlparse


def make_verifier(nbytes: int = 32) -> str:
    return secrets.token_urlsafe(nbytes)


def s256_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


@dataclass
class CodeGrant:
    client_id: str
    redirect_uri: str
    challenge: str
    sub: str
    expires: float
    used: bool = False


@dataclass
class AuthServer:
    clients: dict[str, str]  # client_id -> registered redirect_uri
    code_ttl: float = 60.0
    codes: dict[str, CodeGrant] = field(default_factory=dict)

    def authorize(self, params: dict[str, str], user: str) -> str:
        """Return the redirect URL after the user has logged in and consented."""
        if self.clients.get(params["client_id"]) != params["redirect_uri"]:
            raise PermissionError("redirect_uri mismatch")  # never redirect to an unregistered URI
        if params.get("code_challenge_method") != "S256":
            raise ValueError("only S256 is accepted")
        code = secrets.token_urlsafe(16)
        self.codes[code] = CodeGrant(
            params["client_id"],
            params["redirect_uri"],
            params["code_challenge"],
            user,
            time.time() + self.code_ttl,
        )
        return f"{params['redirect_uri']}?{urlencode({'code': code, 'state': params['state']})}"

    def token(self, code: str, verifier: str, client_id: str, redirect_uri: str) -> dict[str, str]:
        grant = self.codes.get(code)
        if grant is None or grant.used or time.time() > grant.expires:
            raise PermissionError("invalid_grant")
        grant.used = True  # single use, even if the rest fails
        if grant.client_id != client_id or grant.redirect_uri != redirect_uri:
            raise PermissionError("invalid_grant")
        if not secrets.compare_digest(s256_challenge(verifier), grant.challenge):
            raise PermissionError("invalid_grant")
        return {"access_token": secrets.token_urlsafe(24), "token_type": "Bearer", "sub": grant.sub}


@dataclass
class Client:
    client_id: str
    redirect_uri: str
    verifier: str = ""
    state: str = ""

    def start(self) -> dict[str, str]:
        self.verifier, self.state = make_verifier(), secrets.token_urlsafe(16)
        return {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": "docs:read",
            "state": self.state,
            "code_challenge": s256_challenge(self.verifier),
            "code_challenge_method": "S256",
        }

    def handle_redirect(self, url: str) -> str:
        q = {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}
        if not secrets.compare_digest(q.get("state", ""), self.state):
            raise PermissionError("state mismatch")
        return q["code"]
