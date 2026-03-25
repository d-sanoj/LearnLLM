import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.pagination import decode_cursor, encode_cursor


@pytest.fixture
def client():
    return TestClient(create_app())


def test_cursor_round_trip_and_validation():
    assert decode_cursor(encode_cursor(42)) == 42
    assert decode_cursor(None) == 0
    with pytest.raises(ValueError):
        decode_cursor("not-a-cursor")


def test_triage_on_create(client):
    assert (
        client.post("/v1/tickets", json={"title": "Printer jammed"}).json()["category"]
        == "hardware"
    )
    assert (
        client.post("/v1/tickets", json={"title": "Locked out of email"}).json()["category"]
        == "access"
    )


def test_cursor_pagination_walks_all_pages(client):
    for i in range(5):
        client.post("/v1/tickets", json={"title": f"ticket {i}"})
    seen, cursor = [], None
    while True:
        page = client.get(
            "/v1/tickets", params={"limit": 2, **({"cursor": cursor} if cursor else {})}
        ).json()
        seen += [t["id"] for t in page["items"]]
        cursor = page["next_cursor"]
        if cursor is None:
            break
    assert seen == [1, 2, 3, 4, 5]
    assert client.get("/v1/tickets", params={"cursor": "%%%"}).status_code == 400


def test_idempotency_key_replays_and_detects_misuse(client):
    headers = {"Idempotency-Key": "abc-123"}
    first = client.post("/v1/tickets", json={"title": "VPN down"}, headers=headers)
    retry = client.post("/v1/tickets", json={"title": "VPN down"}, headers=headers)
    assert first.json() == retry.json() and retry.headers["idempotent-replayed"] == "true"
    assert len(client.get("/v1/tickets").json()["items"]) == 1
    assert (
        client.post("/v1/tickets", json={"title": "Different"}, headers=headers).status_code == 422
    )


def test_unversioned_route_does_not_exist(client):
    assert client.get("/tickets").status_code == 404
