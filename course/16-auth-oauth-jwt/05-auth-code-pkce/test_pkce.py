import pytest
from authlib.oauth2.rfc7636 import create_s256_code_challenge

from pkce import AuthServer, Client, make_verifier, s256_challenge

REDIRECT = "https://app.example.test/callback"


def test_rfc7636_vector_and_authlib_agree() -> None:
    v = "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"
    assert s256_challenge(v) == "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM"
    other = make_verifier()
    assert 43 <= len(other) <= 128
    assert s256_challenge(other) == create_s256_code_challenge(other)


def setup() -> tuple[AuthServer, Client]:
    return AuthServer({"app": REDIRECT}), Client("app", REDIRECT)


def test_happy_path() -> None:
    server, client = setup()
    code = client.handle_redirect(server.authorize(client.start(), user="priya"))
    tokens = server.token(code, client.verifier, "app", REDIRECT)
    assert tokens["sub"] == "priya" and tokens["token_type"] == "Bearer"


def test_stolen_code_without_verifier_and_reuse() -> None:
    server, client = setup()
    code = client.handle_redirect(server.authorize(client.start(), user="priya"))
    with pytest.raises(PermissionError):
        server.token(code, make_verifier(), "app", REDIRECT)
    with pytest.raises(PermissionError):  # code was burned by the failed attempt
        server.token(code, client.verifier, "app", REDIRECT)


def test_redirect_state_and_expiry() -> None:
    server, client = setup()
    params = client.start()
    with pytest.raises(PermissionError):
        server.authorize({**params, "redirect_uri": "https://evil.example/cb"}, user="priya")
    url = server.authorize(params, user="priya")
    client.state = "something-else"
    with pytest.raises(PermissionError):
        client.handle_redirect(url)
    expired = AuthServer({"app": REDIRECT}, code_ttl=-1)
    c2 = Client("app", REDIRECT)
    code = c2.handle_redirect(expired.authorize(c2.start(), user="priya"))
    with pytest.raises(PermissionError):
        expired.token(code, c2.verifier, "app", REDIRECT)
