"""OpenTelemetry tracing for a RAG pipeline with an in-memory exporter."""

from __future__ import annotations

import hashlib

from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import Status, StatusCode, Tracer

ATTR = {
    "model": "gen_ai.request.model",
    "input_tokens": "gen_ai.usage.input_tokens",
    "output_tokens": "gen_ai.usage.output_tokens",
    "hits": "rag.retrieval.hits",
    "top_score": "rag.retrieval.top_score",
    "question_hash": "rag.question.sha256",
    "question": "rag.question.text",
}

DOCS = {"d1": "refunds take five days", "d2": "shipping is free over fifty euros"}


def make_tracer() -> tuple[Tracer, InMemorySpanExporter]:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    return provider.get_tracer("learnllm.rag"), exporter


class TracedRAG:
    def __init__(
        self, tracer: Tracer, model: str = "fake-model", capture_content: bool = False
    ) -> None:
        self.tracer, self.model, self.capture = tracer, model, capture_content

    def retrieve(self, question: str) -> list[tuple[str, float]]:
        with self.tracer.start_as_current_span("rag.retrieve") as span:
            q = set(question.lower().split())
            scored = [(d, len(q & set(t.split())) / len(q)) for d, t in DOCS.items()]
            hits = [h for h in sorted(scored, key=lambda x: -x[1]) if h[1] > 0]
            span.set_attribute(ATTR["hits"], len(hits))
            span.set_attribute(ATTR["top_score"], hits[0][1] if hits else 0.0)
            return hits

    def generate(self, question: str, context: list[str]) -> str:
        with self.tracer.start_as_current_span("llm.generate") as span:
            span.set_attribute(ATTR["model"], self.model)
            prompt_tokens = len(question.split()) + sum(len(c.split()) for c in context)
            if "FAIL" in question:
                raise RuntimeError("provider returned 500")
            answer = context[0] if context else "I don't know"
            span.set_attribute(ATTR["input_tokens"], prompt_tokens)
            span.set_attribute(ATTR["output_tokens"], len(answer.split()))
            return answer

    def ask(self, question: str) -> str:
        with self.tracer.start_as_current_span("rag.request") as span:
            span.set_attribute(ATTR["question_hash"], hashlib.sha256(question.encode()).hexdigest())
            if self.capture:
                span.set_attribute(ATTR["question"], question)
            try:
                hits = self.retrieve(question)
                return self.generate(question, [DOCS[d] for d, _ in hits])
            except Exception as e:
                span.record_exception(e)
                span.set_status(Status(StatusCode.ERROR, str(e)))
                raise
