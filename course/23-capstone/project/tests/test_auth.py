import time
from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from support_platform.auth import MiniProvider, Principal, TokenVerifier, pkce_pair, require_scopes


class Clock:
    def __init__(self) -> None:
        self.now = time.time()

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def provider(clock: Clock) -> MiniProvider:
    return MiniProvider(clock=clock)


def verifier_for(p: MiniProvider) -> TokenVerifier:
    return TokenVerifier(p.jwks(), p.issuer, p.audience, leeway=0)


def test_code_flow_with_pkce(provider: MiniProvider) -> None:
    verifier, challenge = pkce_pair()
    user = {"sub": "u1", "tenant": "acme", "role": "agent", "email": "ana@example.com"}
    code = provider.authorize("web", "http://localhost/cb", challenge, user)
    with pytest.raises(PermissionError, match="PKCE"):
        provider.token(code, "web", "http://localhost/cb", "wrong-verifier")
    code = provider.authorize("web", "http://localhost/cb", challenge, user)
    tokens = provider.token(code, "web", "http://localhost/cb", verifier)
    with pytest.raises(PermissionError):
        provider.token(code, "web", "http://localhost/cb", verifier)  # codes are single use
    p = verifier_for(provider).verify(tokens["access_token"])
    assert (p.sub, p.tenant, p.role) == ("u1", "acme", "agent")
    assert "tickets:update" in p.scopes and "docs:write" not in p.scopes


def test_rejections(provider: MiniProvider, clock: Clock) -> None:
    v = verifier_for(provider)
    token = provider.issue("u1", "acme", "customer", ttl=60)
    head, body, sig = token.split(".")
    with pytest.raises(PermissionError):
        v.verify(f"{head}.{body}.{sig[::-1]}")
    other = MiniProvider(audience="someone-else", clock=clock)
    with pytest.raises(PermissionError):
        TokenVerifier(other.jwks(), other.issuer, "support-platform").verify(
            other.issue("u", "acme", "customer")
        )
    expired = provider.issue(
        "u1", "acme", "customer", ttl=-60
    )  # PyJWT checks exp against the real clock
    with pytest.raises(PermissionError, match="expired"):
        v.verify(expired)


def test_key_rotation(provider: MiniProvider) -> None:
    old_token = provider.issue("u1", "acme", "customer")
    stale_verifier = verifier_for(provider)
    provider.rotate_key()
    new_token = provider.issue("u1", "acme", "customer")
    with pytest.raises(PermissionError, match="unknown signing key"):
        stale_verifier.verify(new_token)
    fresh = verifier_for(provider)
    assert fresh.verify(old_token).sub == fresh.verify(new_token).sub == "u1"


def test_scopes_in_routes(provider: MiniProvider) -> None:
    app = FastAPI()
    app.state.verifier = verifier_for(provider)

    @app.get("/tickets")
    def tickets(p: Annotated[Principal, Depends(require_scopes("tickets:read"))]) -> dict[str, str]:
        return {"tenant": p.tenant}

    client = TestClient(app)
    assert client.get("/tickets").status_code == 401
    customer = provider.issue("c", "acme", "customer")
    agent = provider.issue("a", "acme", "agent")
    assert (
        client.get("/tickets", headers={"Authorization": f"Bearer {customer}"}).status_code == 403
    )
    assert client.get("/tickets", headers={"Authorization": f"Bearer {agent}"}).json() == {
        "tenant": "acme"
    }
