import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import DB, app
from app.schemas import TicketCreate


@pytest.fixture
def client():
    DB.clear()
    return TestClient(app)


def test_create_returns_201_location_and_filtered_body(client):
    response = client.post("/tickets", json={"title": "Printer jammed"})
    assert response.status_code == 201
    assert response.headers["location"] == "/tickets/1"
    body = response.json()
    assert body["priority"] == "normal" and body["status"] == "open"
    assert "internal_notes" not in body


def test_unknown_fields_and_bad_values_rejected(client):
    assert client.post("/tickets", json={"title": "Printer", "priorty": "high"}).status_code == 422
    errors = client.post("/tickets", json={"title": "x", "priority": "urgent"}).json()["detail"]
    assert {e["loc"][-1] for e in errors} == {"title", "priority"}


def test_patch_changes_only_sent_fields(client):
    client.post("/tickets", json={"title": "VPN down", "priority": "high"})
    body = client.patch("/tickets/1", json={"status": "closed"}).json()
    assert body["status"] == "closed" and body["priority"] == "high" and body["title"] == "VPN down"
    assert client.patch("/tickets/9", json={}).status_code == 404


def test_create_model_directly():
    with pytest.raises(ValidationError):
        TicketCreate(title="ok title", id=5)  # type: ignore[call-arg]
