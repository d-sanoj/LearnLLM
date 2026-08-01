"""A choreographed saga with compensation, over a tiny synchronous event bus."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

Handler = Callable[[dict[str, Any]], None]


@dataclass
class Bus:
    handlers: dict[str, list[Handler]] = field(default_factory=lambda: defaultdict(list))
    history: list[str] = field(default_factory=list)

    def on(self, event: str, handler: Handler) -> None:
        self.handlers[event].append(handler)

    def emit(self, event: str, payload: dict[str, Any]) -> None:
        self.history.append(event)
        for h in list(self.handlers[event]):
            h(payload)
