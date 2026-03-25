import pytest
from fastapi.testclient import TestClient

from app.chat import SYSTEM_PROMPT, FakeLLM, UpstreamError
from app.main import app, get_llm


@pytest.fixture
def fake():
    fake = FakeLLM("Restart the VPN client.")
    app.dependency_overrides[get_llm] = lambda: fake
    yield fake
    app.dependency_overrides.clear()


def test_chat_sends_server_side_system_prompt_and_history(fake):
    client = TestClient(app)
    body = {
        "message": "VPN fails",
        "history": [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}],
    }
    response = client.post("/v1/chat", json=body)
    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "Restart the VPN client." and len(data["request_id"]) == 32
    sent = fake.calls[0]
    assert sent[0] == {"role": "system", "content": SYSTEM_PROMPT}
    assert [m["role"] for m in sent] == ["system", "user", "assistant", "user"]


def test_validation_limits(fake):
    client = TestClient(app)
    assert client.post("/v1/chat", json={"message": ""}).status_code == 422
    assert client.post("/v1/chat", json={"message": "x" * 4001}).status_code == 422
    assert (
        client.post(
            "/v1/chat", json={"message": "hi", "history": [{"role": "system", "content": "x"}]}
        ).status_code
        == 422
    )


def test_provider_failure_becomes_502():
    class Broken:
        def complete(self, messages):
            raise UpstreamError("provider said: internal details")

    app.dependency_overrides[get_llm] = lambda: Broken()
    response = TestClient(app).post("/v1/chat", json={"message": "hi"})
    app.dependency_overrides.clear()
    assert response.status_code == 502
    assert "internal details" not in response.text
