import secrets
from urllib.parse import parse_qs, urlparse

import jwt
import pytest
from authlib.oauth2.rfc7636 import create_s256_code_challenge
from fastapi.testclient import TestClient

from authserver.app import create_app
from authserver.store import ISSUER, RegisteredClient, Store

CB = "http://app.local/cb"


@pytest.fixture
def setup() -> tuple[Store, TestClient]:
    store = Store()
    store.clients["spa"] = RegisteredClient("spa", (CB,), frozenset({"chat:read", "chat:write"}))
    store.clients["bot"] = RegisteredClient("bot", (), frozenset({"usage:read"}), secret="s3cret")
    return store, TestClient(create_app(store))


def login(client: TestClient) -> tuple[dict, str]:
    verifier, state = secrets.token_urlsafe(32), "st-123"
    r = client.get(
        "/authorize",
        params={
            "client_id": "spa",
            "redirect_uri": CB,
            "state": state,
            "scope": "chat:read admin",
            "code_challenge": create_s256_code_challenge(verifier),
            "login_hint": "priya",
        },
        follow_redirects=False,
    )
    assert r.status_code == 302
    q = parse_qs(urlparse(r.headers["location"]).query)
    assert q["state"] == [state]
    tok = client.post(
        "/token",
        data={
            "grant_type": "authorization_code",
            "client_id": "spa",
            "code": q["code"][0],
            "redirect_uri": CB,
            "code_verifier": verifier,
        },
    )
    assert tok.status_code == 200, tok.text
    return tok.json(), q["code"][0]


def test_code_flow_and_jwks(setup: tuple[Store, TestClient]) -> None:
    _, client = setup
    body, code = login(client)
    assert body["scope"] == "chat:read"  # 'admin' was not allowed for this client
    jwk = jwt.PyJWKSet.from_dict(client.get("/.well-known/jwks.json").json())["k1"]
    claims = jwt.decode(
        body["access_token"], jwk.key, algorithms=["RS256"], audience="learnllm-api", issuer=ISSUER
    )
    assert claims["sub"] == "priya" and claims["client_id"] == "spa"
    replay = client.post(
        "/token",
        data={
            "grant_type": "authorization_code",
            "client_id": "spa",
            "code": code,
            "redirect_uri": CB,
            "code_verifier": "x" * 43,
        },
    )
    assert replay.json()["error"] == "invalid_grant"


def test_bad_redirect_is_not_followed(setup: tuple[Store, TestClient]) -> None:
    _, client = setup
    r = client.get(
        "/authorize",
        params={
            "client_id": "spa",
            "redirect_uri": "http://evil/cb",
            "state": "s",
            "code_challenge": "c",
            "login_hint": "priya",
        },
        follow_redirects=False,
    )
    assert r.status_code == 400


def test_refresh_rotation_and_reuse_detection(setup: tuple[Store, TestClient]) -> None:
    store, client = setup
    body, _ = login(client)
    first = body["refresh_token"]
    r1 = client.post(
        "/token", data={"grant_type": "refresh_token", "client_id": "spa", "refresh_token": first}
    )
    second = r1.json()["refresh_token"]
    assert second != first
    reuse = client.post(
        "/token", data={"grant_type": "refresh_token", "client_id": "spa", "refresh_token": first}
    )
    assert reuse.json()["error"] == "invalid_grant"
    assert second not in store.refresh  # whole family revoked after replay


def test_client_credentials(setup: tuple[Store, TestClient]) -> None:
    _, client = setup
    bad = client.post(
        "/token",
        data={"grant_type": "client_credentials", "client_id": "bot", "client_secret": "no"},
    )
    assert bad.status_code == 401
    ok = client.post(
        "/token",
        data={
            "grant_type": "client_credentials",
            "client_id": "bot",
            "client_secret": "s3cret",
            "scope": "usage:read chat:write",
        },
    ).json()
    assert ok["scope"] == "usage:read" and "refresh_token" not in ok
    public = client.post("/token", data={"grant_type": "client_credentials", "client_id": "spa"})
    assert public.json()["error"] == "unauthorized_client"
