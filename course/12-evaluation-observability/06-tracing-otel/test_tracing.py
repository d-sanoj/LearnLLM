import pytest
from opentelemetry.trace import StatusCode

from tracing import ATTR, TracedRAG, make_tracer


def test_span_tree_and_attributes() -> None:
    tracer, exporter = make_tracer()
    assert TracedRAG(tracer).ask("how long do refunds take") == "refunds take five days"
    spans = {s.name: s for s in exporter.get_finished_spans()}
    assert set(spans) == {"rag.request", "rag.retrieve", "llm.generate"}
    root = spans["rag.request"]
    for child in ("rag.retrieve", "llm.generate"):
        parent = spans[child].parent
        assert parent is not None and parent.span_id == root.context.span_id
        assert spans[child].context.trace_id == root.context.trace_id
    gen = spans["llm.generate"].attributes or {}
    assert gen[ATTR["model"]] == "fake-model"
    assert gen[ATTR["output_tokens"]] == 4
    assert (spans["rag.retrieve"].attributes or {})[ATTR["hits"]] == 1


def test_content_not_captured_by_default() -> None:
    tracer, exporter = make_tracer()
    TracedRAG(tracer).ask("refunds")
    root = next(s for s in exporter.get_finished_spans() if s.name == "rag.request")
    attrs = root.attributes or {}
    assert ATTR["question"] not in attrs
    assert len(str(attrs[ATTR["question_hash"]])) == 64
    tracer2, exporter2 = make_tracer()
    TracedRAG(tracer2, capture_content=True).ask("refunds")
    root2 = next(s for s in exporter2.get_finished_spans() if s.name == "rag.request")
    assert (root2.attributes or {})[ATTR["question"]] == "refunds"


def test_errors_recorded() -> None:
    tracer, exporter = make_tracer()
    with pytest.raises(RuntimeError):
        TracedRAG(tracer).ask("refunds FAIL")
    root = next(s for s in exporter.get_finished_spans() if s.name == "rag.request")
    assert root.status.status_code == StatusCode.ERROR
    assert root.events[0].name == "exception"
