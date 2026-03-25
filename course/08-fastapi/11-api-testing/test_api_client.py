import httpx
import pytest

from app import app


def test_create_and_read(client):
    created = client.post("/tickets", json={"title": "Printer jammed"})
    assert created.status_code == 201
    assert client.get(f"/tickets/{created.json()['id']}").json() == {
        "id": 1,
        "title": "Printer jammed",
        "owner": "ada",
    }


def test_each_test_gets_a_fresh_database(client):
    assert client.get("/tickets/1").status_code == 404


def test_validation(client):
    assert client.post("/tickets", json={"title": "x"}).status_code == 422


@pytest.mark.anyio
async def test_async_client_through_asgi_transport(client):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post("/tickets", json={"title": "Async ticket"})
    assert response.status_code == 201


@pytest.fixture
def anyio_backend():
    return "asyncio"
