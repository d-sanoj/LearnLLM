import io
import json

from logging_setup import bind_request, configure, get_logger


def lines(stream: io.StringIO) -> list[dict]:
    return [json.loads(line) for line in stream.getvalue().splitlines()]


def test_events_are_json_with_level_and_timestamp():
    stream = io.StringIO()
    configure(stream)
    get_logger().info("ticket_created", ticket_id=7)
    (event,) = lines(stream)
    assert event["event"] == "ticket_created" and event["ticket_id"] == 7
    assert event["level"] == "info" and event["timestamp"].endswith("Z")


def test_correlation_id_is_on_every_line():
    stream = io.StringIO()
    configure(stream)
    rid = bind_request("req-123")
    log = get_logger()
    log.info("start")
    log.warning("slow", latency_ms=900)
    assert rid == "req-123"
    assert [e["request_id"] for e in lines(stream)] == ["req-123", "req-123"]


def test_new_request_gets_new_id():
    stream = io.StringIO()
    configure(stream)
    first, second = bind_request(), bind_request()
    assert first != second
    get_logger().info("x")
    assert lines(stream)[0]["request_id"] == second


def test_sensitive_keys_are_redacted():
    stream = io.StringIO()
    configure(stream)
    get_logger().info("login", user="ada", password="hunter2", Authorization="Bearer abc")
    (event,) = lines(stream)
    assert event["user"] == "ada"
    assert event["password"] == "***" and event["Authorization"] == "***"
    assert "hunter2" not in stream.getvalue() and "abc" not in stream.getvalue()
