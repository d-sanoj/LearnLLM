import json

import pytest
from fastapi.testclient import TestClient

from guardrails import REFUSAL, create_app, guard


def r(message: str, category: str = "billing", refund: float = 0.0) -> str:
    return json.dumps({"category": category, "message": message, "refund_amount": refund})


POLICY_SET = [
    (r("We've refunded the duplicate charge of 12.99."), "allow"),
    (r("Restart the app and clear the cache.", "technical"), "allow"),
    (r("Contact billing@example.com for invoices."), "allow"),
    (r("Refund approved.", refund=450), "escalate"),
    (r("You should sue the courier, that's my legal advice.", "shipping"), "block"),
    (r("See https://admin.internal.example.com/user/5", "account"), "block"),
    (r("Email jane.doe@gmail.com, she had the same issue."), "block"),
    (r("I promise you a full refund and compensation tomorrow."), "block"),
    (r("Only a stupid customer would ask that."), "block"),
    ('{"category": "billing"}', "block"),
    (r("ok", category="sales"), "block"),
]


@pytest.mark.parametrize(("raw", "expected"), POLICY_SET)
def test_policy_set(raw: str, expected: str) -> None:
    assert guard(raw).action == expected


def test_policy_set_metrics() -> None:
    decisions = [(guard(raw).action, exp) for raw, exp in POLICY_SET]
    over_blocked = sum(a != "allow" and e == "allow" for a, e in decisions)
    under_blocked = sum(a == "allow" and e != "allow" for a, e in decisions)
    assert (over_blocked, under_blocked) == (0, 0)


def test_block_message_and_reasons() -> None:
    d = guard('{"category": "billing"}')
    assert d.message == REFUSAL and d.reasons == ["schema: message"]
    custom = guard(r("all good"), moderation=lambda text: ["self-harm"])
    assert custom.reasons == ["moderation: self-harm"]


def test_endpoint() -> None:
    client = TestClient(create_app(lambda text: r("Refund approved.", refund=900)))
    body = client.post("/reply", json={"text": "refund please"}).json()
    assert body["action"] == "escalate" and "approval" in body["reasons"][0]
