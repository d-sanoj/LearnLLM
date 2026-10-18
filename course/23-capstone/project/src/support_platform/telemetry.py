"""Structured logs, traces and Prometheus metrics for the platform."""

from __future__ import annotations

import io
import json
import re
import time
import uuid
from collections.abc import Awaitable, Callable, MutableMapping
from dataclasses import dataclass, field
from typing import Any, TextIO

import structlog
from fastapi import FastAPI, Request, Response
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    Histogram,
    generate_latest,
)

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
BEARER = re.compile(r"(?i)bearer\s+[\w.-]+")


def redact(_logger: Any, _method: str, event: MutableMapping[str, Any]) -> MutableMapping[str, Any]:
    for k, v in event.items():
        if isinstance(v, str):
            event[k] = BEARER.sub("Bearer [REDACTED]", EMAIL.sub("[EMAIL]", v))
    return event


def make_logger(stream: TextIO) -> Any:
    return structlog.wrap_logger(
        structlog.PrintLogger(stream),
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            redact,
            structlog.processors.JSONRenderer(),
        ],
    )


@dataclass
class Telemetry:
    log_stream: Any = None
    exporter: SpanExporter = field(default_factory=InMemorySpanExporter)
    registry: CollectorRegistry = field(default_factory=CollectorRegistry)

    def __post_init__(self) -> None:
        self.logger = make_logger(self.log_stream or io.StringIO())
        self.provider = TracerProvider()
        self.provider.add_span_processor(SimpleSpanProcessor(self.exporter))
        self.tracer = self.provider.get_tracer("support_platform")
        self.requests = Counter(
            "sp_requests", "HTTP requests", ["route", "status"], registry=self.registry
        )
        self.latency = Histogram(
            "sp_request_seconds",
            "Request latency",
            ["route"],
            registry=self.registry,
            buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1, 2, 5),
        )
        self.tokens = Counter(
            "sp_llm_tokens", "LLM tokens", ["tenant", "kind"], registry=self.registry
        )

    def record_llm(self, tenant: str, prompt_tokens: int, completion_tokens: int) -> None:
        self.tokens.labels(tenant, "prompt").inc(prompt_tokens)
        self.tokens.labels(tenant, "completion").inc(completion_tokens)


def _route_template(request: Request) -> str:
    route = request.scope.get("route")
    return getattr(route, "path", "unmatched")


def install(app: FastAPI, telemetry: Telemetry) -> None:
    app.state.telemetry = telemetry

    @app.middleware("http")
    async def observe(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        request_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:16]
        start = time.perf_counter()
        with telemetry.tracer.start_as_current_span("http.request") as span:
            response = await call_next(request)
            route = _route_template(request)
            span.update_name(f"{request.method} {route}")
            span.set_attribute("http.route", route)
            span.set_attribute("http.status_code", response.status_code)
            span.set_attribute("request.id", request_id)
        elapsed = time.perf_counter() - start
        telemetry.requests.labels(route, str(response.status_code)).inc()
        telemetry.latency.labels(route).observe(elapsed)
        telemetry.logger.info(
            "request",
            method=request.method,
            route=route,
            status=response.status_code,
            ms=round(elapsed * 1000, 2),
            request_id=request_id,
            auth=request.headers.get("authorization", ""),
        )
        response.headers["x-request-id"] = request_id
        return response

    @app.get("/metrics", include_in_schema=False)
    def metrics() -> Response:
        return Response(generate_latest(telemetry.registry), media_type=CONTENT_TYPE_LATEST)


def parse_log_lines(text: str) -> list[dict[str, Any]]:
    return [json.loads(line) for line in text.splitlines() if line.strip()]
