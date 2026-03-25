import pytest
from fastapi.testclient import TestClient

from app.deps import CLEANUP_LOG, Repository, Settings, get_repository, get_settings
from app.main import app


@pytest.fixture
def client():
    app.dependency_overrides[get_settings] = lambda: Settings(
        api_key="test-key", service_name="tickets-test"
    )
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_settings_override(client):
    assert client.get("/info").json() == {"service": "tickets-test"}


def test_api_key_dependency(client):
    assert client.get("/tickets/1").status_code == 401
    assert client.get("/tickets/1", headers={"X-API-Key": "wrong"}).status_code == 401
    assert (
        client.get("/tickets/1", headers={"X-API-Key": "test-key"}).json()["title"]
        == "Printer jammed"
    )


def test_repository_override_with_fake_data(client):
    app.dependency_overrides[get_repository] = lambda: Repository({7: "Fake ticket"})
    response = client.get("/tickets/7", headers={"X-API-Key": "test-key"})
    assert response.json() == {"id": 7, "title": "Fake ticket"}


def test_yield_dependency_cleanup_runs(client):
    CLEANUP_LOG.clear()
    client.get("/tickets/1", headers={"X-API-Key": "test-key"})
    assert CLEANUP_LOG == ["repository closed"]
