import pytest
from fastapi.testclient import TestClient

from search.api import create_app


@pytest.fixture
def client() -> TestClient:
    c = TestClient(create_app())
    docs = [
        {"id": "a", "text": "reset your password from the login page", "tags": ["account"]},
        {"id": "b", "text": "refunds are processed within five days", "tags": ["billing"]},
        {"id": "c", "text": "password rules require twelve characters", "tags": ["security"]},
    ]
    assert c.post("/documents", json={"documents": docs}).status_code == 201
    return c


def test_search_ranks_by_similarity(client: TestClient) -> None:
    hits = client.get("/search", params={"q": "reset password", "k": 2}).json()["hits"]
    assert [h["id"] for h in hits] == ["a", "c"]
    assert hits[0]["score"] >= hits[1]["score"]


def test_tag_filter(client: TestClient) -> None:
    hits = client.get("/search", params={"q": "password", "tag": "security"}).json()["hits"]
    assert [h["id"] for h in hits] == ["c"]


def test_upsert_and_delete(client: TestClient) -> None:
    client.post("/documents", json={"documents": [{"id": "b", "text": "refunds take ten days"}]})
    assert client.get("/healthz").json()["documents"] == 3
    hit = client.get("/search", params={"q": "refunds", "k": 1}).json()["hits"][0]
    assert hit["text"] == "refunds take ten days"
    assert client.delete("/documents/b").status_code == 204
    assert client.delete("/documents/b").status_code == 404


@pytest.mark.parametrize("params", [{"q": ""}, {"q": "x", "k": 0}, {"q": "x", "k": 51}])
def test_validation(client: TestClient, params: dict[str, str | int]) -> None:
    assert client.get("/search", params=params).status_code == 422
