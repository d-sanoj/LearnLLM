import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from dedupe import IdempotencyStore, IdempotentConsumer, create_app, fingerprint


def test_consumer_skips_redelivery() -> None:
    credits: list[int] = []
    c = IdempotentConsumer(lambda p: credits.append(p["amount"]), max_ids=2)
    assert c.handle("m1", {"amount": 10})
    assert not c.handle("m1", {"amount": 10})
    assert credits == [10]
    c.handle("m2", {"amount": 1})
    c.handle("m3", {"amount": 1})
    assert "m1" not in c.seen  # bounded memory evicts the oldest ids


def test_http_retry_returns_same_response() -> None:
    app = create_app()
    client = TestClient(app)
    h = {"Idempotency-Key": "key-0001-abc"}
    first = client.post("/refunds", json={"ticket_id": 1, "amount_cents": 500}, headers=h)
    again = client.post("/refunds", json={"ticket_id": 1, "amount_cents": 500}, headers=h)
    assert first.status_code == again.status_code == 201
    assert first.json() == again.json()
    assert len(app.state.refunds) == 1
    other = client.post("/refunds", json={"ticket_id": 1, "amount_cents": 999}, headers=h)
    assert other.status_code == 422
    assert (
        client.post("/refunds", json={"ticket_id": 1, "amount_cents": 500}).status_code == 422
    )  # key required


def test_in_flight_and_expiry() -> None:
    now = [0.0]
    store = IdempotencyStore(ttl=60, clock=lambda: now[0])
    fp = fingerprint({"a": 1})
    assert store.begin("k", fp) is None
    with pytest.raises(HTTPException) as exc:
        store.begin("k", fp)
    assert exc.value.status_code == 409
    store.finish("k", 201, {"id": 1})
    replay = store.begin("k", fp)
    assert replay is not None and replay.body == {"id": 1}
    now[0] = 61
    assert store.begin("k", fp) is None  # expired: executes again
