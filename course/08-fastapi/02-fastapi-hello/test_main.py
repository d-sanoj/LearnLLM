import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_query_parameters_filter_and_limit(client):
    assert [t["id"] for t in client.get("/tickets", params={"status": "open"}).json()] == [1, 3]
    assert len(client.get("/tickets", params={"limit": 1}).json()) == 1


def test_validation_errors_are_422(client):
    assert client.get("/tickets", params={"limit": 0}).status_code == 422
    assert client.get("/tickets", params={"status": "pending"}).status_code == 422
    assert client.get("/tickets/abc").status_code == 422


def test_path_parameter_and_404(client):
    assert client.get("/tickets/2").json()["title"] == "VPN down"
    response = client.get("/tickets/99")
    assert response.status_code == 404 and "not found" in response.json()["detail"]


def test_openapi_document(client):
    spec = client.get("/openapi.json").json()
    assert spec["info"]["title"] == "Ticket API"
    assert {"/health", "/tickets", "/tickets/{ticket_id}"} <= set(spec["paths"])
