import pytest

from outbox import DedupingConsumer, TicketStore, relay
from saga import build


def test_happy_path() -> None:
    bus, billing, tickets, pager = build({"acme": 10}, {1: "normal"})
    bus.emit("EscalationRequested", {"customer": "acme", "ticket_id": 1, "cost": 4})
    assert billing.credits["acme"] == 6 and tickets.priority[1] == "urgent" and pager.pages == [1]
    assert bus.history == ["EscalationRequested", "CreditsReserved", "PriorityRaised"]


def test_failure_compensates_in_reverse() -> None:
    bus, billing, tickets, pager = build({"acme": 10}, {1: "normal"}, tickets_fail=True)
    bus.emit("EscalationRequested", {"customer": "acme", "ticket_id": 1, "cost": 4})
    assert billing.credits["acme"] == 10 and tickets.priority[1] == "normal" and pager.pages == []
    assert bus.history[-2:] == ["PriorityUpdateFailed", "CreditsReleased"]


def test_rejected_before_any_change() -> None:
    bus, billing, _, pager = build({"acme": 1}, {1: "normal"})
    bus.emit("EscalationRequested", {"customer": "acme", "ticket_id": 1, "cost": 4})
    assert (
        bus.history[-1] == "CreditsRejected" and billing.credits["acme"] == 1 and pager.pages == []
    )


def test_outbox_atomic_and_redelivery_safe() -> None:
    store = TicketStore()
    with pytest.raises(RuntimeError):
        store.open_ticket("lost", fail_after_insert=True)
    assert store.counts() == (0, 0)
    store.open_ticket("Refund")
    consumer = DedupingConsumer()
    with pytest.raises(RuntimeError):
        relay(store, consumer, crash_before_mark=True)
    assert relay(store, consumer) == 1  # published again after the crash
    assert relay(store, consumer) == 0
    assert len(consumer.handled) == 1
