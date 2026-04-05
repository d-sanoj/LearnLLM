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
