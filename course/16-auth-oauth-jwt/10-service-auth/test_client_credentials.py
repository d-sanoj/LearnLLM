import time

import jwt
import pytest

from client_credentials import (
    ApiKeys,
    CachingClient,
    Issuer,
    check_binding,
    decode,
    self_signed_cert,
    thumbprint,
)


class Clock:
    def __init__(self) -> None:
        self.t = time.time()

    def __call__(self) -> float:
        return self.t


def test_client_credentials_and_caching() -> None:
    clock = Clock()
    issuer = Issuer({"agent": ("pw", {"tools:search", "tools:tickets"})}, clock=clock)
    with pytest.raises(PermissionError):
        issuer.client_credentials("agent", "wrong", {"tools:search"})
    client = CachingClient(issuer, "agent", "pw", {"tools:search", "admin"})
    t1 = client.token()
    assert decode(t1, aud="gateway")["scope"] == "tools:search"
    clock.t += 200
    assert client.token() == t1 and issuer.issued == 1
    clock.t += 80  # within the 30 s refresh window
    client.token()  # decode() is not called here, so a future fake clock is fine
    assert issuer.issued == 2


def test_token_exchange_downscopes_with_actor() -> None:
    issuer = Issuer({})
    user_token = issuer._sign(
        {"sub": "priya", "aud": "gateway", "scope": "docs:read docs:write"}, 300
    )
    tool_token = issuer.exchange(
        user_token, actor="agent-7", audience="docs-tool", scope={"docs:read"}
    )
    claims = decode(tool_token, aud="docs-tool")
    assert (
        claims["sub"] == "priya"
        and claims["act"] == {"sub": "agent-7"}
        and claims["scope"] == "docs:read"
    )
    with pytest.raises(PermissionError):
        issuer.exchange(user_token, actor="agent-7", audience="docs-tool", scope={"admin"})
    with pytest.raises(jwt.InvalidAudienceError):
        decode(tool_token, aud="gateway")


def test_certificate_binding() -> None:
    cert, other = self_signed_cert("agent-7"), self_signed_cert("attacker")
    claims = {"sub": "agent-7", "cnf": {"x5t#S256": thumbprint(cert)}}
    assert check_binding(claims, cert)
    assert not check_binding(claims, other)
    assert not check_binding({"sub": "x"}, cert)


def test_api_keys() -> None:
    keys = ApiKeys()
    key = keys.create({"chat:write"})
    assert key.startswith("lllm_")
    assert keys.check(key, "chat:write") and not keys.check(key, "keys:manage")
    assert not keys.check(key[:-1] + ("A" if key[-1] != "A" else "B"), "chat:write")
    assert all(key.split("_")[-1] not in str(r) for r in keys.records.values())
