"""Static discovery, a heartbeat registry with round robin, and readiness probes."""

from __future__ import annotations

import itertools
import time
from collections.abc import Callable
from dataclasses import dataclass, field

import httpx


class NoInstance(LookupError):
    pass


@dataclass
class StaticDiscovery:
    urls: dict[str, str]

    def resolve(self, service: str) -> str:
        try:
            return self.urls[service]
        except KeyError as exc:
            raise NoInstance(service) from exc


@dataclass
class Registry:
    ttl: float = 15.0
    clock: Callable[[], float] = time.monotonic
    instances: dict[str, dict[str, float]] = field(
        default_factory=dict
    )  # service -> url -> last heartbeat
    _rr: dict[str, itertools.count[int]] = field(default_factory=dict)

    def heartbeat(self, service: str, url: str) -> None:
        self.instances.setdefault(service, {})[url] = self.clock()

    def deregister(self, service: str, url: str) -> None:
        self.instances.get(service, {}).pop(url, None)

    def healthy(self, service: str) -> list[str]:
        now = self.clock()
        return sorted(u for u, t in self.instances.get(service, {}).items() if now - t <= self.ttl)

    def resolve(self, service: str) -> str:
        urls = self.healthy(service)
        if not urls:
            raise NoInstance(service)
        counter = self._rr.setdefault(service, itertools.count())
        return urls[next(counter) % len(urls)]


def readiness(deps: dict[str, str], client: httpx.Client) -> dict[str, object]:
    """Probe each dependency's /healthz; ready only if all respond 200."""
    checks: dict[str, str] = {}
    for name, url in deps.items():
        try:
            r = client.get(f"{url.rstrip('/')}/healthz", timeout=1.0)
            checks[name] = "ok" if r.status_code == 200 else f"status {r.status_code}"
        except httpx.HTTPError as exc:
            checks[name] = f"error {type(exc).__name__}"
    return {"ready": all(v == "ok" for v in checks.values()), "checks": checks}
