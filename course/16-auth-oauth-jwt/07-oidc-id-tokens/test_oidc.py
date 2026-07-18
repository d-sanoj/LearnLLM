import jwt
import pytest

from oidc import Provider, validate_id_token


@pytest.fixture(scope="module")
def idp() -> Provider:
    return Provider()


def check(idp: Provider, token: str, client: str = "app", nonce: str = "n-1") -> dict:
    return validate_id_token(token, idp.discovery(), idp.jwks(), client, nonce)


def test_discovery_and_happy_path(idp: Provider) -> None:
    d = idp.discovery()
    assert d["jwks_uri"].endswith("/.well-known/jwks.json") and "openid" in d["scopes_supported"]
    claims = check(idp, idp.id_token("user-42", "app", "n-1", email="a@example.test"))
    assert claims["sub"] == "user-42" and claims["email"] == "a@example.test"


def test_rejections(idp: Provider) -> None:
    with pytest.raises(jwt.InvalidTokenError, match="nonce"):
        check(idp, idp.id_token("u", "app", "other-nonce"))
    with pytest.raises(jwt.InvalidAudienceError):
        check(idp, idp.id_token("u", "someone-else", "n-1"))
    with pytest.raises(jwt.ExpiredSignatureError):
        check(idp, idp.id_token("u", "app", "n-1", ttl=-60))


def test_key_rotation() -> None:
    idp = Provider()
    old_token = idp.id_token("u", "app", "n-1")
    idp.rotate()
    new_token = idp.id_token("u", "app", "n-1")
    assert jwt.get_unverified_header(new_token)["kid"] == "k2"
    assert len(idp.jwks()["keys"]) == 2
    check(idp, old_token)
    check(idp, new_token)
    idp.retire("k1")
    with pytest.raises(jwt.InvalidTokenError, match="unknown kid"):
        check(idp, old_token)
    with pytest.raises(ValueError):
        idp.retire("k2")
