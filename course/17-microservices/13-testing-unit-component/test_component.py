import httpx
import pytest
from gateway.app import create_app as gateway_app
from tickets.app import create_app as tickets_app
from tickets.repo import MemoryRepo
from triage.app import create_app as triage_app
from triage.classifier import KeywordFakeLLM

pytestmark = pytest.mark.anyio
NEW = {"customer": "acme", "subject": "Login broken", "body": "password reset email never arrives"}


def client_for(app: object) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")  # type: ignore[arg-type]


async def test_tickets_component() -> None:
    async with client_for(tickets_app(MemoryRepo())) as c:
        created = (await c.post("/tickets", json=NEW)).json()
        assert created["status"] == "open"
        r = await c.patch(f"/tickets/{created['id']}", json={"status": "resolved"})
        assert r.json()["status"] == "resolved"
        assert (await c.get("/tickets", params={"status": "open"})).json() == []


async def test_triage_component() -> None:
    async with client_for(triage_app(KeywordFakeLLM())) as c:
        r = await c.post("/triage", json={"subject": NEW["subject"], "body": NEW["body"]})
        assert r.status_code == 200 and r.json()["category"] == "bug"


async def test_gateway_with_real_downstream_apps() -> None:
    routes = {"tickets": tickets_app(MemoryRepo()), "triage": triage_app(KeywordFakeLLM())}

    class Router(httpx.AsyncBaseTransport):
        def __init__(self) -> None:
            self.inner = {host: httpx.ASGITransport(app=app) for host, app in routes.items()}

        async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
            return await self.inner[request.url.host].handle_async_request(request)

    gw = gateway_app({"tickets": "http://tickets", "triage": "http://triage"}, transport=Router())
    auth = {"Authorization": "Bearer t"}
    async with gw.router.lifespan_context(gw), client_for(gw) as c:
        created = (await c.post("/api/tickets", json=NEW, headers=auth)).json()
        triaged = await c.post(f"/api/tickets/{created['id']}/triage", headers=auth)
        assert triaged.status_code == 200
        assert triaged.json()["status"] == "triaged" and triaged.json()["category"] == "bug"
