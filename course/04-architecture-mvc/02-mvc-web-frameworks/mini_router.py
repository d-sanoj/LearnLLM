"""A framework-free router showing how MVC maps onto request handling."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

Handler = Callable[..., Any]


@dataclass(frozen=True)
class Response:
    status: int
    body: str
    content_type: str = "application/json"


def _compile(pattern: str) -> re.Pattern[str]:
    regex = re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", pattern)
    return re.compile(f"^{regex}$")


class Router:
    def __init__(self) -> None:
        self._routes: list[tuple[str, re.Pattern[str], Handler]] = []

    def route(self, method: str, pattern: str) -> Callable[[Handler], Handler]:
        def register(handler: Handler) -> Handler:
            self._routes.append((method.upper(), _compile(pattern), handler))
            return handler

        return register

    def get(self, pattern: str) -> Callable[[Handler], Handler]:
        return self.route("GET", pattern)

    def post(self, pattern: str) -> Callable[[Handler], Handler]:
        return self.route("POST", pattern)

    def dispatch(self, method: str, path: str, body: dict[str, Any] | None = None) -> Response:
        path_matched = False
        for route_method, regex, handler in self._routes:
            match = regex.match(path)
            if not match:
                continue
            path_matched = True
            if route_method != method.upper():
                continue
            kwargs = match.groupdict()
            if body is not None:
                kwargs["body"] = body
            return render(handler(**kwargs))
        return (
            Response(405, '{"error": "method not allowed"}')
            if path_matched
            else Response(404, '{"error": "not found"}')
        )


def render(result: Any) -> Response:
    """The 'view': turn a controller's return value into a response."""
    if isinstance(result, Response):
        return result
    if isinstance(result, tuple):
        status, payload = result
        return Response(status, json.dumps(payload))
    return Response(200, json.dumps(result))


# Model: in-memory data and rules.
TICKETS: dict[int, dict[str, Any]] = {1: {"id": 1, "title": "Printer jammed"}}
router = Router()


@router.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: str) -> Any:  # controller
    ticket = TICKETS.get(int(ticket_id))
    return ticket if ticket else (404, {"error": "no such ticket"})


@router.post("/tickets")
def create_ticket(body: dict[str, Any]) -> Any:  # controller
    title = str(body.get("title", "")).strip()
    if not title:
        return 422, {"error": "title is required"}
    new_id = max(TICKETS, default=0) + 1
    ticket = {"id": new_id, "title": title}
    TICKETS[new_id] = ticket
    return 201, ticket
