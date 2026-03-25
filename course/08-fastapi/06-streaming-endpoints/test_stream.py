import json

import pytest
from fastapi.testclient import TestClient

from app.stream import app, sse


@pytest.fixture
def client():
    return TestClient(app)


def parse(text):
    events = []
    for block in text.strip().split("\n\n"):
        fields = dict(line.split(": ", 1) for line in block.splitlines())
        events.append((fields.get("event"), json.loads(fields["data"])))
    return events


def test_sse_format():
    assert sse("done", {}) == "event: done\ndata: {}\n\n"


def test_raw_stream_concatenates(client):
    with client.stream("GET", "/v1/stream/raw", params={"q": "vpn"}) as response:
        text = "".join(response.iter_text())
    assert text.strip() == "You asked about vpn. Try restarting first."


def test_sse_stream_emits_tokens_then_done(client):
    with client.stream("GET", "/v1/stream/sse", params={"q": "printer"}) as response:
        assert response.headers["content-type"].startswith("text/event-stream")
        events = parse(response.read().decode())
    assert events[-1] == ("done", {})
    assert (
        "".join(e[1]["token"] for e in events[:-1]).strip().startswith("You asked about printer.")
    )


def test_error_mid_stream_is_reported_as_event(client):
    with client.stream("GET", "/v1/stream/sse", params={"q": "FAIL"}) as response:
        events = parse(response.read().decode())
    assert response.status_code == 200
    assert events[0] == (None, {"token": "Partial "})
    assert events[-1] == ("error", {"message": "generation failed"})
