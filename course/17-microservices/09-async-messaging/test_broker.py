import fakeredis
import pytest

from broker import InMemoryBroker, RedisStreamsBus
from events import TicketOpened, TicketTriaged, from_message


def test_event_round_trip_and_forward_compat() -> None:
    e = TicketOpened(ticket_id=1, subject="Refund", body="charged twice")
    msg = e.to_message()
    assert msg["type"] == "TicketOpened" and msg["version"] == "1"
    assert from_message(msg) == e
    newer = TicketTriaged(ticket_id=1, category="billing", priority="high").to_message()
    newer["data"] = newer["data"][:-1] + ', "confidence": 0.9}'
    assert isinstance(from_message(newer), TicketTriaged)


def test_in_memory_fan_out_and_sharing() -> None:
    b = InMemoryBroker()
    for i in range(4):
        b.publish("tickets", {"n": str(i)})
    assert len(b.read("tickets", "triage", "t1", count=2)) == 2
    assert [m["n"] for _, m in b.read("tickets", "triage", "t2")] == ["2", "3"]
    assert len(b.read("tickets", "knowledge", "k1")) == 4  # another group sees everything
    b.ack("tickets", "triage", 0)
    assert set(b.pending[("tickets", "triage")]) == {1, 2, 3}


@pytest.fixture
def bus() -> RedisStreamsBus:
    bus = RedisStreamsBus(fakeredis.FakeRedis(decode_responses=True))
    for group in ("triage", "knowledge"):
        bus.ensure_group("tickets", group)
    bus.ensure_group("tickets", "triage")  # idempotent
    return bus


def test_redis_groups(bus: RedisStreamsBus) -> None:
    for i in range(3):
        bus.publish("tickets", TicketOpened(ticket_id=i, subject="s", body="b").to_message())
    a = bus.read("tickets", "triage", "worker-a", count=2)
    b = bus.read("tickets", "triage", "worker-b")
    assert len(a) == 2 and len(b) == 1
    assert len(bus.read("tickets", "knowledge", "k")) == 3
    for mid, _ in a + b:
        bus.ack("tickets", "triage", mid)
    assert bus.pending_count("tickets", "triage") == 0


def test_crashed_consumer_messages_are_reclaimed(bus: RedisStreamsBus) -> None:
    bus.publish("tickets", TicketOpened(ticket_id=7, subject="s", body="b").to_message())
    bus.read("tickets", "triage", "crashy")  # never acks
    assert bus.pending_count("tickets", "triage") == 1
    claimed = bus.reclaim("tickets", "triage", "rescuer")
    assert from_message(claimed[0][1]).ticket_id == 7  # type: ignore[attr-defined]
    bus.ack("tickets", "triage", claimed[0][0])
    assert bus.pending_count("tickets", "triage") == 0
