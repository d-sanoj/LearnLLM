"""Alert delivery with retry and fallback, built around a small port."""

from __future__ import annotations

from typing import Protocol


class DeliveryError(Exception):
    pass


class Channel(Protocol):
    name: str

    def send(self, recipient: str, message: str) -> None: ...


class Notifier:
    def __init__(
        self, primary: Channel, fallback: Channel | None = None, attempts: int = 2
    ) -> None:
        if attempts < 1:
            raise ValueError("attempts must be >= 1")
        self.primary = primary
        self.fallback = fallback
        self.attempts = attempts

    def notify(self, recipient: str, message: str) -> str:
        """Deliver ``message``; return the name of the channel that succeeded."""
        if not message.strip():
            raise ValueError("message is empty")
        for _ in range(self.attempts):
            try:
                self.primary.send(recipient, message)
                return self.primary.name
            except DeliveryError:
                continue
        if self.fallback is not None:
            self.fallback.send(recipient, message)
            return self.fallback.name
        raise DeliveryError(f"{self.primary.name} failed after {self.attempts} attempts")
