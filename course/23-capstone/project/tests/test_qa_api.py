import json

import pytest
from fastapi.testclient import TestClient

from support_platform.api.qa import REFUSAL, RejectedInput
from support_platform.app import Container, build_container, create_app


@pytest.fixture
def container() -> Container:
    return build_container()


@pytest.fixture
def client(container: Container) -> TestClient:
    return TestClient(create_app(container))


def auth(container: Container, tenant: str = "acme", role: str = "customer") -> dict[str, str]:
    return {
        "Authorization": f"Bearer {container.provider.issue('u1', tenant, role, 'ana@example.com')}"
    }


def test_answer_with_citations(client: TestClient, container: Container) -> None:
    r = client.post("/ask", json={"question": "How long do refunds take?"}, headers=auth(container))
    body = r.json()
    assert r.status_code == 200 and not body["refused"]
    assert "5 business days" in body["answer"]
    assert body["citations"][0]["source"] == "help/refunds.md"
    globex = client.post(
        "/ask", json={"question": "How long do refunds take?"}, headers=auth(container, "globex")
    ).json()
    assert "10 business days" in globex["answer"]  # FR-2: tenant's own documents only


def test_refusals(client: TestClient, container: Container) -> None:
    body = client.post(
        "/ask", json={"question": "What is the weather in Paris?"}, headers=auth(container)
    ).json()
    assert body["refused"] and body["answer"] == REFUSAL and body["citations"] == []
    assert container.llm.usage == []  # the model was not called


def test_auth_and_validation(client: TestClient, container: Container) -> None:
    assert client.post("/ask", json={"question": "refunds?"}).status_code == 401
    assert client.post("/ask", json={"question": "?"}, headers=auth(container)).status_code == 422
    assert client.get("/healthz").json()["status"] == "ok"


def test_sse_stream(client: TestClient, container: Container) -> None:
    r = client.post(
        "/ask/stream", json={"question": "What does error E-1042 mean?"}, headers=auth(container)
    )
    assert r.headers["content-type"].startswith("text/event-stream")
    events = [block.split("\n") for block in r.text.strip().split("\n\n")]
    names = [e[0].removeprefix("event: ") for e in events]
    assert names[0] == "token" and names[-2:] == ["citations", "done"]
    text = "".join(
        json.loads(e[1].removeprefix("data: ")) for e in events if e[0] == "event: token"
    )
    assert "declined" in text
    citations = json.loads(events[-2][1].removeprefix("data: "))
    assert citations["citations"][0]["source"] == "help/errors.md"


def test_preprocess_hook(container: Container) -> None:
    def reject(question: str) -> str:
        raise RejectedInput("injection")

    container.qa.preprocess = reject
    body = (
        TestClient(create_app(container))
        .post("/ask", json={"question": "anything at all"}, headers=auth(container))
        .json()
    )
    assert body["refused"] and body["reason"] == "rejected: injection"
