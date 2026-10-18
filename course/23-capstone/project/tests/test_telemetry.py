import io

from fastapi.testclient import TestClient

from support_platform.app import build_container, create_app
from support_platform.telemetry import Telemetry, make_logger, parse_log_lines


def test_redacting_logger() -> None:
    stream = io.StringIO()
    make_logger(stream).info("ticket from ana@example.com", header="Bearer abc.def.ghi")
    line = parse_log_lines(stream.getvalue())[0]
    assert line["event"] == "ticket from [EMAIL]" and line["header"] == "Bearer [REDACTED]"
    assert line["level"] == "info" and "timestamp" in line
