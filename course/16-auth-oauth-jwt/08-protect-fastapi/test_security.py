import time

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from jwt.algorithms import RSAAlgorithm

from api.app import create_app
from api.security import TokenVerifier

ISS, AUD = "http://idp.local", "chat-api"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
JWKS = {
    "keys": [{**RSAAlgorithm.to_jwk(KEY.public_key(), as_dict=True), "kid": "k1", "alg": "RS256"}]
}


def token(
    sub: str, scope: str, ttl: int = 300, key: rsa.RSAPrivateKey = KEY, aud: str = AUD
) -> str:
    now = int(time.time())
    claims = {"iss": ISS, "aud": aud, "sub": sub, "scope": scope, "iat": now, "exp": now + ttl}
    return jwt.encode(claims, key, algorithm="RS256", headers={"kid": "k1"})


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(TokenVerifier(JWKS, ISS, AUD)))


def auth(t: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {t}"}


def test_401_cases(client: TestClient) -> None:
    r = client.get("/conversations/c1")
    assert r.status_code == 401 and r.headers["www-authenticate"] == "Bearer"
    other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    for bad in (
        token("ada", "chat:read", ttl=-60),
        token("ada", "chat:read", key=other_key),
        token("ada", "chat:read", aud="other"),
        "not-a-jwt",
    ):
        r = client.get("/conversations/c1", headers=auth(bad))
        assert r.status_code == 401
        assert 'error="invalid_token"' in r.headers["www-authenticate"]


def test_403_insufficient_scope(client: TestClient) -> None:
    r = client.post(
        "/conversations/c1", json={"text": "hi"}, headers=auth(token("ada", "chat:read"))
    )
    assert r.status_code == 403
    assert "insufficient_scope" in r.headers["www-authenticate"]


def test_ownership(client: TestClient) -> None:
    ada = auth(token("ada", "chat:read chat:write"))
    bob = auth(token("bob", "chat:read chat:write"))
    assert client.post("/conversations/c1", json={"text": "hi"}, headers=ada).json() == {"count": 1}
    assert client.get("/conversations/c1", headers=ada).json()["messages"] == ["hi"]
    assert client.get("/conversations/c1", headers=bob).status_code == 404
    assert client.post("/conversations/c1", json={"text": "x"}, headers=bob).status_code == 403
