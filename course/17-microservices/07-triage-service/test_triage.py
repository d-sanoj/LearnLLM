import json

from fastapi.testclient import TestClient

from triage.app import create_app
from triage.classifier import (
    FALLBACK,
    MAX_BODY_CHARS,
    KeywordFakeLLM,
    LLMUnavailable,
    ScriptedLLM,
    classify,
)

GOOD = json.dumps({"category": "bug", "priority": "high", "summary": "App crashes on upload"})


def test_keyword_fake_through_api() -> None:
    client = TestClient(create_app(KeywordFakeLLM()))
    r = client.post("/triage", json={"subject": "Refund please", "body": "I was charged twice"})
    assert r.status_code == 200
    assert r.json() == {"category": "billing", "priority": "high", "summary": "Refund please"}
    assert client.post("/triage", json={"subject": "", "body": "x"}).status_code == 422


def test_repair_then_fallback() -> None:
    assert classify(ScriptedLLM(["not json", GOOD]), "s", "b").category == "bug"
    bad_label = json.dumps({"category": "spam", "priority": "high", "summary": "x"})
    assert classify(ScriptedLLM([bad_label, "{}"]), "s", "b") == FALLBACK


def test_body_is_truncated() -> None:
    fake = KeywordFakeLLM()
    classify(fake, "Long", "a" * (MAX_BODY_CHARS * 3))
    assert len(fake.calls[0][-1]["content"]) < MAX_BODY_CHARS + 50


def test_provider_down_is_503() -> None:
    client = TestClient(create_app(ScriptedLLM([LLMUnavailable("timeout")])))
    r = client.post("/triage", json={"subject": "s", "body": "b"})
    assert r.status_code == 503 and "retry" in r.json()["detail"]
