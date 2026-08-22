import httpx
import pytest

from e2e_runner import Platform

AUTH = {"Authorization": "Bearer e2e-token"}


@pytest.fixture(scope="module")
def platform():  # type: ignore[no-untyped-def]
    with Platform() as p:
        yield p


def test_support_journey(platform: Platform) -> None:
    with httpx.Client(base_url=platform.url("gateway"), headers=AUTH, timeout=10) as gw:
        created = gw.post(
            "/api/tickets",
            json={"customer": "acme", "subject": "Refund", "body": "I was charged twice"},
        )
        assert created.status_code == 201
        tid = created.json()["id"]
        triaged = gw.post(f"/api/tickets/{tid}/triage").json()
        assert triaged["category"] == "billing" and triaged["status"] == "triaged"
        resolved = gw.patch(f"/api/tickets/{tid}", json={"status": "resolved"})
        assert resolved.json()["status"] == "resolved"
        assert gw.get("/api/tickets", params={"status": "resolved"}).json()[0]["id"] == tid
        assert httpx.get(f"{platform.url('gateway')}/api/tickets").status_code == 401


def test_triage_down_returns_502_and_ticket_stays_open(platform: Platform) -> None:
    platform.stop("triage")
    try:
        with httpx.Client(base_url=platform.url("gateway"), headers=AUTH, timeout=10) as gw:
            tid = gw.post(
                "/api/tickets",
                json={"customer": "acme", "subject": "Login", "body": "cannot log in"},
            ).json()["id"]
            assert gw.post(f"/api/tickets/{tid}/triage").status_code == 502
            assert gw.get(f"/api/tickets/{tid}").json()["status"] == "open"
    finally:
        platform.start("triage")
