from fastapi.testclient import TestClient
from prometheus_client.parser import text_string_to_metric_families

from metrics_app import create_app


def scrape(client: TestClient) -> dict[tuple[str, tuple[tuple[str, str], ...]], float]:
    text = client.get("/metrics").text
    out = {}
    for family in text_string_to_metric_families(text):
        for s in family.samples:
            out[(s.name, tuple(sorted(s.labels.items())))] = s.value
    return out


def test_counters_and_histogram() -> None:
    c = TestClient(create_app())
    c.post("/chat", json={"message": "hello there"})
    c.post("/chat", json={"message": "hi", "model": "large"})
    m = scrape(c)
    assert m[("llm_requests_total", (("model", "small"), ("status", "ok")))] == 1
    assert m[("llm_tokens_total", (("direction", "input"), ("model", "small")))] == 2
    assert m[("llm_tokens_total", (("direction", "output"), ("model", "small")))] == 3
    assert m[("llm_request_seconds_count", (("model", "large"),))] == 1
    assert m[("llm_inflight_requests", ())] == 0


def test_errors_counted() -> None:
    c = TestClient(create_app())
    assert c.post("/chat", json={"message": "ERROR please"}).status_code == 502
    m = scrape(c)
    assert m[("llm_requests_total", (("model", "small"), ("status", "error")))] == 1
    assert m[("llm_request_seconds_count", (("model", "small"),))] == 1


def test_label_values_are_bounded() -> None:
    c = TestClient(create_app())
    for i in range(5):
        c.post("/chat", json={"message": "x", "model": f"user-supplied-{i}"})
    models = {
        dict(labels).get("model") for (name, labels) in scrape(c) if name == "llm_requests_total"
    }
    assert models == {"other"}


def test_registries_are_isolated() -> None:
    a, b = TestClient(create_app()), TestClient(create_app())
    a.post("/chat", json={"message": "x"})
    assert ("llm_requests_total", (("model", "small"), ("status", "ok"))) not in scrape(b)
