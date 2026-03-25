import pytest
from fastapi.testclient import TestClient

from app.middleware import create_app


@pytest.fixture
def client():
    return TestClient(create_app(), raise_server_exceptions=False)


def test_not_found_problem_details(client):
    response = client.get("/tickets/7", headers={"X-Request-ID": "req-1"})
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"
    body = response.json()
    assert body["type"].endswith("/ticket-not-found") and body["instance"] == "/tickets/7"
    assert body["request_id"] == "req-1"


def test_conflict_and_validation(client):
    assert client.get("/tickets/42").json()["status"] == 409
    body = client.get("/tickets/abc").json()
    assert body["status"] == 422 and body["errors"][0]["loc"] == ["path", "ticket_id"]


def test_unexpected_errors_hide_details(client):
    response = client.get("/boom")
    assert response.status_code == 500
    assert "secret" not in response.text


def test_request_id_generated_and_returned(client):
    response = client.get("/tickets/1")
    assert len(response.headers["x-request-id"]) == 32


def test_cors_preflight(client):
    allowed = client.options(
        "/tickets/1",
        headers={"Origin": "https://helpdesk.example.com", "Access-Control-Request-Method": "GET"},
    )
    assert allowed.headers["access-control-allow-origin"] == "https://helpdesk.example.com"
    denied = client.options(
        "/tickets/1",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
    )
    assert "access-control-allow-origin" not in denied.headers
