"""FastAPI app exposing Prometheus metrics for LLM calls."""

from __future__ import annotations

import time

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)
from pydantic import BaseModel


class ChatIn(BaseModel):
    message: str
    model: str = "small"


def create_app() -> FastAPI:
    registry = CollectorRegistry()
    requests = Counter("llm_requests", "LLM requests", ["model", "status"], registry=registry)
    tokens = Counter("llm_tokens", "Tokens processed", ["model", "direction"], registry=registry)
    latency = Histogram(
        "llm_request_seconds",
        "LLM request latency",
        ["model"],
        buckets=(0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
        registry=registry,
    )
    inflight = Gauge("llm_inflight_requests", "In-flight LLM requests", registry=registry)
    app = FastAPI()
    allowed_models = {"small", "large"}

    @app.post("/chat")
    def chat(body: ChatIn) -> dict[str, str]:
        model = body.model if body.model in allowed_models else "other"  # bound label values
        start = time.perf_counter()
        with inflight.track_inprogress():
            try:
                if "ERROR" in body.message:
                    raise RuntimeError("upstream failed")
                answer = f"echo: {body.message}"
            except RuntimeError:
                requests.labels(model, "error").inc()
                raise HTTPException(502, "model provider error") from None
            finally:
                latency.labels(model).observe(time.perf_counter() - start)
        requests.labels(model, "ok").inc()
        tokens.labels(model, "input").inc(len(body.message.split()))
        tokens.labels(model, "output").inc(len(answer.split()))
        return {"answer": answer}

    @app.get("/metrics")
    def metrics() -> Response:
        return Response(generate_latest(registry), media_type=CONTENT_TYPE_LATEST)

    return app
