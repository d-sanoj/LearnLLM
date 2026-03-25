from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any


class IdempotencyConflict(Exception):
    """The same key was reused with a different request body."""


@dataclass
class StoredResponse:
    fingerprint: str
    status: int
    body: dict[str, Any]


class IdempotencyStore:
    def __init__(self) -> None:
        self._items: dict[str, StoredResponse] = {}

    @staticmethod
    def fingerprint(payload: dict[str, Any]) -> str:
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()

    def lookup(self, key: str, payload: dict[str, Any]) -> StoredResponse | None:
        stored = self._items.get(key)
        if stored and stored.fingerprint != self.fingerprint(payload):
            raise IdempotencyConflict(key)
        return stored

    def save(self, key: str, payload: dict[str, Any], status: int, body: dict[str, Any]) -> None:
        self._items[key] = StoredResponse(self.fingerprint(payload), status, body)
