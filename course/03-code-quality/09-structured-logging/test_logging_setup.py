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
