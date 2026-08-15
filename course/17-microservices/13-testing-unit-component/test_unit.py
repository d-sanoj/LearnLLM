import json

import pytest
from gateway.routes import forwarded, resolve
from tickets.repo import can_transition
from triage.classifier import FALLBACK, ScriptedLLM, classify, parse


@pytest.mark.parametrize(
    ("text", "ok"),
    [
        ('{"category": "bug", "priority": "low", "summary": "x"}', True),
        ('{"category": "bug", "priority": "low"}', False),
        ('{"category": "spam", "priority": "low", "summary": "x"}', False),
        ("```json\n{}\n```", False),
        ("", False),
    ],
)
def test_parse(text: str, ok: bool) -> None:
    assert (parse(text) is not None) is ok


def test_classify_falls_back() -> None:
    assert classify(ScriptedLLM(["no", "still no"]), "s", "b") == FALLBACK
    good = json.dumps({"category": "account", "priority": "normal", "summary": "reset"})
    assert classify(ScriptedLLM([good]), "s", "b").category == "account"


@pytest.mark.parametrize(
    ("old", "new", "ok"),
    [
        ("open", "triaged", True),
        ("triaged", "resolved", True),
        ("resolved", "open", True),
        ("triaged", "open", False),
        ("resolved", "triaged", False),
    ],
)
def test_transitions(old: str, new: str, ok: bool) -> None:
    assert can_transition(old, new) is ok


def test_gateway_helpers() -> None:
    assert resolve("/triage", {"triage": "http://t/"}) == ("http://t", "/triage")
    assert forwarded({"Authorization": "a", "Cookie": "c", "X-Request-ID": "r"}) == {
        "Authorization": "a",
        "X-Request-ID": "r",
    }
