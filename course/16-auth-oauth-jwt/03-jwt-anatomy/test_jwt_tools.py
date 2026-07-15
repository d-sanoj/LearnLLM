import base64
import json

import jwt
import pytest

from jwt_tools import issue, peek, rsa_keypair, verify

SECRET = "a-test-secret-that-is-at-least-32-bytes-long"


def b64(obj: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(obj).encode()).rstrip(b"=").decode()


@pytest.fixture(scope="module")
def keys() -> tuple[bytes, bytes]:
    return rsa_keypair()


def test_round_trips(keys: tuple[bytes, bytes]) -> None:
    private, public = keys
    assert verify(issue(SECRET, "HS256", "ada", scope="chat"), SECRET, "HS256")["scope"] == "chat"
    token = issue(private, "RS256", "ada")
    assert verify(token, public, "RS256")["sub"] == "ada"
    header, payload = peek(token)
    assert header["alg"] == "RS256" and header["kid"] == "key-1" and payload["sub"] == "ada"


def test_rejects_alg_none() -> None:
    forged = f"{b64({'alg': 'none', 'typ': 'JWT'})}.{b64({'sub': 'admin'})}."
    with pytest.raises(jwt.InvalidTokenError):
        verify(forged, SECRET, "HS256")


def test_rejects_algorithm_confusion(keys: tuple[bytes, bytes]) -> None:
    _, public = keys
    token = issue(SECRET, "HS256", "attacker")
    with pytest.raises(jwt.InvalidTokenError):
        verify(token, public, "RS256")


def test_rejects_expired_and_wrong_audience() -> None:
    with pytest.raises(jwt.ExpiredSignatureError):
        verify(issue(SECRET, "HS256", "ada", ttl=-60), SECRET, "HS256")
    with pytest.raises(jwt.InvalidAudienceError):
        verify(issue(SECRET, "HS256", "ada", aud="other-api"), SECRET, "HS256")
    with pytest.raises(jwt.InvalidSignatureError):
        verify(issue(SECRET, "HS256", "ada"), SECRET + "x", "HS256")
