import pytest
from fastapi.testclient import TestClient

from tickets.app import create_app
from tickets.repo import MemoryRepo, SqliteRepo, can_transition


@pytest.fixture(params=["memory", "sqlite"])
def client(request: pytest.FixtureRequest) -> TestClient:
    repo = MemoryRepo() if request.param == "memory" else SqliteRepo()
    return TestClient(create_app(repo))


NEW = {"customer": "acme", "subject": "Refund", "body": "I was charged twice"}


def test_create_get_list(client: TestClient) -> None:
    r = client.post("/tickets", json=NEW)
    assert r.status_code == 201
    t = r.json()
    assert t["id"] == 1 and t["status"] == "open" and t["category"] is None
    assert client.get("/tickets/1").json() == t
    client.post("/tickets", json={**NEW, "subject": "Login"})
    assert len(client.get("/tickets").json()) == 2
    assert client.get("/tickets/99").status_code == 404
    assert client.post("/tickets", json={**NEW, "subject": ""}).status_code == 422


def test_patch_and_transitions(client: TestClient) -> None:
    client.post("/tickets", json=NEW)
    r = client.patch(
        "/tickets/1", json={"status": "triaged", "category": "billing", "priority": "high"}
    )
    assert r.status_code == 200 and r.json()["category"] == "billing"
    assert [t["id"] for t in client.get("/tickets", params={"status": "triaged"}).json()] == [1]
    assert client.patch("/tickets/1", json={"status": "open"}).status_code == 409
    assert client.patch("/tickets/1", json={"status": "resolved"}).json()["status"] == "resolved"
    assert client.patch("/tickets/1", json={"status": "open"}).status_code == 200
    assert client.patch("/tickets/42", json={"status": "open"}).status_code == 404


def test_transition_rules() -> None:
    assert can_transition("open", "open")
    assert can_transition("open", "resolved")
    assert not can_transition("triaged", "open")
