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


def test_request_metrics_traces_and_logs() -> None:
    stream = io.StringIO()
    telemetry = Telemetry(log_stream=stream)
    container = build_container()
    client = TestClient(create_app(container, telemetry=telemetry))
    token = container.provider.issue("u1", "acme", "customer", "ana@example.com")
    r = client.post(
        "/ask",
        json={"question": "How do I reset my password?"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200 and len(r.headers["x-request-id"]) == 16
    client.get("/tickets/does-not-exist")
    text = client.get("/metrics").text
    assert 'sp_requests_total{route="/ask",status="200"} 1.0' in text
    assert 'route="unmatched",status="404"' in text  # raw paths never become labels
    assert 'sp_llm_tokens_total{kind="prompt",tenant="acme"}' in text
    spans = telemetry.exporter.get_finished_spans()  # type: ignore[attr-defined]
    assert any(s.name == "POST /ask" and s.attributes["http.status_code"] == 200 for s in spans)
    logs = parse_log_lines(stream.getvalue())
    assert logs[0]["route"] == "/ask" and token not in stream.getvalue()
