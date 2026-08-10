import httpx
import pytest

from config import ConfigError, load_settings
from discovery import NoInstance, Registry, StaticDiscovery, readiness

ENV = {
    "SERVICE_NAME": "gateway",
    "TICKETS_URL": "http://tickets:8000",
    "TRIAGE_URL": "http://triage:8000",
    "REDIS_URL": "redis://redis:6379/0",
    "API_TOKEN": "super-secret",
    "FEATURE_AUTO_TRIAGE": "yes",
}


def test_valid_settings_hide_secret() -> None:
    s = load_settings(ENV)
    assert s.port == 8000 and s.feature_auto_triage and s.api_token == "super-secret"
    assert "super-secret" not in repr(s)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"TICKETS_URL": ""}, "missing required settings: TICKETS_URL"),
        ({"TRIAGE_URL": "triage:8000"}, "TRIAGE_URL must be"),
        ({"REDIS_URL": "http://redis"}, "REDIS_URL must be"),
        ({"PORT": "eighty"}, "invalid number"),
        ({"PORT": "70000"}, "PORT must be"),
        ({"FEATURE_AUTO_TRIAGE": "maybe"}, "must be a boolean"),
    ],
)
def test_invalid_settings_fail_fast(change: dict[str, str], message: str) -> None:
    with pytest.raises(ConfigError, match=message):
        load_settings({**ENV, **change})


def test_static_and_registry() -> None:
    assert StaticDiscovery({"tickets": "http://t"}).resolve("tickets") == "http://t"
    now = [0.0]
    reg = Registry(ttl=10, clock=lambda: now[0])
    reg.heartbeat("tickets", "http://t1")
    reg.heartbeat("tickets", "http://t2")
    assert [reg.resolve("tickets") for _ in range(4)] == [
        "http://t1",
        "http://t2",
        "http://t1",
        "http://t2",
    ]
    now[0] = 8
    reg.heartbeat("tickets", "http://t2")
    now[0] = 12
    assert reg.healthy("tickets") == ["http://t2"]
    reg.deregister("tickets", "http://t2")
    with pytest.raises(NoInstance):
        reg.resolve("tickets")


def test_readiness() -> None:
    def handler(req: httpx.Request) -> httpx.Response:
        if req.url.host == "triage":
            raise httpx.ConnectError("refused", request=req)
        return httpx.Response(200 if req.url.host == "tickets" else 503)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        r = readiness(
            {"tickets": "http://tickets", "triage": "http://triage", "redis": "http://redis"},
            client,
        )
    assert r == {
        "ready": False,
        "checks": {"tickets": "ok", "triage": "error ConnectError", "redis": "status 503"},
    }
