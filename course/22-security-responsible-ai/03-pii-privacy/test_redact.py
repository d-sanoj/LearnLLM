import logging
from datetime import UTC, datetime, timedelta

import pytest

from redact import detect, pseudonymise, restore, retention_action

TEXT = (
    "Hi, I'm writing about TCK-104233. Email me at jo.bloggs@example.com or call +44 20 7946 0958. "
    "Card 4111 1111 1111 1111 was charged twice. Ship to SW1A 1AA. Again: jo.bloggs@example.com"
)


def test_detection() -> None:
    types = [r.entity_type for r in detect(TEXT)]
    assert {"TICKET_ID", "EMAIL_ADDRESS", "CREDIT_CARD", "PHONE_NUMBER", "UK_POSTCODE"} <= set(
        types
    )
    assert not any(
        r.entity_type == "CREDIT_CARD" for r in detect("order 4111 1111 1111 1112")
    )  # fails Luhn


def test_pseudonymise_round_trip(caplog: pytest.LogCaptureFixture) -> None:
    red = pseudonymise(TEXT)
    assert "jo.bloggs" not in red.text and "4111" not in red.text and "SW1A" not in red.text
    assert "TCK-104233" in red.text  # kept for routing
    assert red.text.count("<EMAIL_ADDRESS_1>") == 2  # same value, same placeholder
    with caplog.at_level(logging.INFO):
        logging.getLogger("triage").info("sending %r", red)
    assert "jo.bloggs" not in caplog.text and "hidden" in caplog.text
    reply = "We refunded the card <CREDIT_CARD_1> and emailed <EMAIL_ADDRESS_1>."
    assert "jo.bloggs@example.com" in restore(reply, red.mapping)


def test_retention() -> None:
    now = datetime(2026, 10, 3, tzinfo=UTC)
    assert retention_action("llm_trace", now - timedelta(days=31), now=now) == "delete"
    assert retention_action("llm_trace", now - timedelta(days=29), now=now) == "keep"
    assert (
        retention_action("ticket", now - timedelta(days=900), legal_hold=True, now=now)
        == "keep (legal hold)"
    )
