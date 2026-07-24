"""Route table and header rules for the gateway."""

from __future__ import annotations

ROUTES = {"tickets": "tickets", "triage": "triage"}  # first path segment after /api -> service name
FORWARD_HEADERS = ("authorization", "content-type", "x-request-id")


def resolve(path: str, services: dict[str, str]) -> tuple[str, str]:
    """Map '/tickets/3' to ('http://tickets:8000', '/tickets/3')."""
    first = path.strip("/").split("/", 1)[0]
    service = ROUTES.get(first)
    if service is None or service not in services:
        raise LookupError(first)
    return services[service].rstrip("/"), "/" + path.strip("/")


def forwarded(headers: dict[str, str]) -> dict[str, str]:
    return {k: v for k, v in headers.items() if k.lower() in FORWARD_HEADERS}
