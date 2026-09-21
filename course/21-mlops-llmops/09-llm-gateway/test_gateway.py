from typing import Any

import pytest
from fastapi.testclient import TestClient

from gateway.app import Provider, create_app
from gateway.policies import ExactCache, Ledger, RetryableProviderError, cost

MSG = [{"role": "user", "content": "Classify: refund please"}]


def ok(deployment: str, messages: list[dict[str, str]], temperature: float) -> dict[str, Any]:
    return {
        "text": f"billing (from {deployment})",
        "usage": {"prompt_tokens": 1000, "completion_tokens": 100},
    }


def rate_limited(
    deployment: str, messages: list[dict[str, str]], temperature: float
) -> dict[str, Any]:
    raise RetryableProviderError("429")


@pytest.fixture
def ledger() -> Ledger:
    return Ledger(budgets={"acme": 1.0, "tiny": 0.0001})


def test_routing_fallback_and_cost(ledger: Ledger) -> None:
    providers: dict[str, Provider] = {"provider-a/small": rate_limited, "provider-b/small": ok}
    client = TestClient(create_app(providers, ledger))
    r = client.post(
        "/v1/chat/completions",
        json={"model": "triage-default", "messages": MSG},
        headers={"x-tenant": "acme"},
    )
    assert r.status_code == 200
    assert r.headers["x-deployment"] == "provider-b/small"
    assert float(r.headers["x-cost-usd"]) == pytest.approx(cost("provider-b/small", 1000, 100))
    assert ledger.spent["acme"] == pytest.approx(0.00028)


def test_cache_only_for_deterministic_requests(ledger: Ledger) -> None:
    calls: list[str] = []

    def counting(d: str, m: list[dict[str, str]], t: float) -> dict[str, Any]:
        calls.append(d)
        return ok(d, m, t)

    client = TestClient(create_app({"provider-a/small": counting}, ledger, ExactCache()))
    for _ in range(2):
        r = client.post(
            "/v1/chat/completions",
            json={"model": "triage-default", "messages": MSG},
            headers={"x-tenant": "acme"},
        )
    assert r.headers["x-cache"] == "hit" and len(calls) == 1
    client.post(
        "/v1/chat/completions",
        json={"model": "triage-default", "messages": MSG, "temperature": 0.7},
        headers={"x-tenant": "acme"},
    )
    assert len(calls) == 2
    other = client.post(
        "/v1/chat/completions",
        json={"model": "triage-default", "messages": MSG},
        headers={"x-tenant": "globex"},
    )
    assert other.status_code == 429  # no budget for unknown tenants


def test_budget_and_total_failure(ledger: Ledger) -> None:
    client = TestClient(create_app({"provider-a/small": ok}, ledger))
    first = client.post(
        "/v1/chat/completions",
        json={"model": "triage-default", "messages": MSG},
        headers={"x-tenant": "tiny"},
    )
    assert first.status_code == 200
    again = client.post(
        "/v1/chat/completions",
        json={"model": "triage-default", "messages": MSG + MSG},
        headers={"x-tenant": "tiny"},
    )
    assert again.status_code == 429
    down = TestClient(
        create_app({"provider-a/large": rate_limited, "provider-b/large": rate_limited}, ledger)
    )
    r = down.post(
        "/v1/chat/completions",
        json={"model": "answer-quality", "messages": MSG},
        headers={"x-tenant": "acme"},
    )
    assert r.status_code == 503 and len(r.json()["detail"]["errors"]) == 2
    assert (
        down.post(
            "/v1/chat/completions",
            json={"model": "nope", "messages": MSG},
            headers={"x-tenant": "acme"},
        ).status_code
        == 404
    )
