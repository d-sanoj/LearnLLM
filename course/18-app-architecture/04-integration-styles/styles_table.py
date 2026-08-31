"""Integration styles and a chooser for an interaction's requirements."""

from __future__ import annotations

from dataclasses import dataclass

STYLES = {
    "rest": "Resource-oriented HTTP/JSON with OpenAPI contracts",
    "grpc": "Protobuf contracts over HTTP/2 with streaming",
    "graphql": "Client-selected fields from one endpoint",
    "webhook": "HTTP callbacks to third-party URLs",
    "event_stream": "Publish/subscribe through a broker",
    "sse": "Server-Sent Events over HTTP for streaming to browsers",
}


@dataclass(frozen=True)
class Interaction:
    consumer: str  # "browser", "internal_service", "third_party"
    needs_answer_now: bool = True
    streaming: bool = False
    fan_out: bool = False  # several consumers react
    many_resources_per_screen: bool = False


def choose(i: Interaction) -> tuple[str, str]:
    if i.consumer == "third_party" and not i.needs_answer_now:
        return "webhook", "notify external systems when something happens; sign and retry"
    if not i.needs_answer_now:
        return "event_stream", "caller does not wait; consumers react independently" + (
            " (fan-out)" if i.fan_out else ""
        )
    if i.streaming:
        if i.consumer == "browser":
            return "sse", "browsers consume token streams easily over plain HTTP"
        return "grpc", "bidirectional or server streaming between services with typed contracts"
    if i.consumer == "browser" and i.many_resources_per_screen:
        return "graphql", "one round trip with exactly the fields the screen needs"
    if i.consumer == "internal_service":
        return "rest", "simple internal calls; switch to gRPC when latency or streaming demands it"
    return "rest", "broadest tooling and caching for public and partner APIs"
