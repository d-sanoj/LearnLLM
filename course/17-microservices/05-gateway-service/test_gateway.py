import json

import httpx
import pytest
from fastapi.testclient import TestClient

from gateway.app import create_app
from gateway.routes import resolve

SERVICES = {"tickets": "http://tickets", "triage": "http://triage"}
AUTH = {"Authorization": "Bearer t0ken", "X-Request-ID": "req-1"}


def fake_backend(seen: list[httpx.Request]) -> httpx.MockTransport:
    ticket = {
        "id": 1,
        "customer": "c",
        "subject": "Refund",
        "body": "charged twice",
        "status": "open",
    }

    def handler(req: httpx.Request) -> httpx.Response:
        seen.append(req)
        if req.url.host == "tickets" and req.method == "GET" and req.url.path == "/tickets/1":
            return httpx.Response(200, json=ticket)
        if req.url.host == "tickets" and req.method == "GET" and req.url.path == "/tickets":
            return httpx.Response(
                200, json=[ticket], headers={"x-request-id": req.headers.get("x-request-id", "")}
            )
        if req.url.host == "tickets" and req.method == "GET":
            return httpx.Response(404, json={"detail": "not found"})
        if req.url.host == "triage":
            return httpx.Response(
                200, json={"category": "billing", "priority": "high", "summary": "double charge"}
            )
        if req.method == "PATCH":
            return httpx.Response(200, json={**ticket, **json.loads(req.content)})
        return httpx.Response(500)

    return httpx.MockTransport(handler)


def test_resolve() -> None:
    assert resolve("tickets/3", SERVICES) == ("http://tickets", "/tickets/3")
    with pytest.raises(LookupError):
        resolve("billing/1", SERVICES)


def test_proxy_forwards_auth_and_request_id() -> None:
    seen: list[httpx.Request] = []
    with TestClient(create_app(SERVICES, fake_backend(seen))) as client:
        r = client.get("/api/tickets?status=open", headers=AUTH)
        assert r.status_code == 200 and r.json()[0]["id"] == 1
        assert seen[0].headers["authorization"] == "Bearer t0ken"
        assert seen[0].url.query == b"status=open"
        assert r.headers["x-request-id"] == "req-1"
        assert client.get("/api/tickets/9", headers=AUTH).status_code == 404
        assert client.get("/api/billing/1", headers=AUTH).status_code == 404


def test_requires_bearer() -> None:
    with TestClient(create_app(SERVICES, fake_backend([]))) as client:
        assert client.get("/api/tickets").status_code == 401


def test_aggregate_triage() -> None:
    seen: list[httpx.Request] = []
    with TestClient(create_app(SERVICES, fake_backend(seen))) as client:
        r = client.post("/api/tickets/1/triage", headers=AUTH)
        assert r.status_code == 200
        assert r.json()["category"] == "billing" and r.json()["status"] == "triaged"
        assert [(q.method, q.url.host) for q in seen] == [
            ("GET", "tickets"),
            ("POST", "triage"),
            ("PATCH", "tickets"),
        ]


def test_failure_mapping() -> None:
    def boom(req: httpx.Request) -> httpx.Response:
        if req.url.host == "tickets":
            raise httpx.ConnectError("refused", request=req)
        raise httpx.ReadTimeout("slow", request=req)

    with TestClient(create_app(SERVICES, httpx.MockTransport(boom))) as client:
        assert client.get("/api/tickets", headers=AUTH).status_code == 502
        assert client.post("/api/triage", headers=AUTH, json={}).status_code == 504
