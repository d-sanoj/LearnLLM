"""An in-memory broker and a Redis Streams bus with consumer groups."""

from __future__ import annotations

from collections import defaultdict
from typing import Any


class InMemoryBroker:
    """Each group gets every message; members of a group take turns (round robin)."""

    def __init__(self) -> None:
        self.log: dict[str, list[dict[str, str]]] = defaultdict(list)
        self.offsets: dict[tuple[str, str], int] = defaultdict(int)
        self.pending: dict[tuple[str, str], dict[int, str]] = defaultdict(
            dict
        )  # (stream, group) -> idx -> consumer

    def publish(self, stream: str, msg: dict[str, str]) -> int:
        self.log[stream].append(msg)
        return len(self.log[stream]) - 1

    def read(
        self, stream: str, group: str, consumer: str, count: int = 10
    ) -> list[tuple[int, dict[str, str]]]:
        start = self.offsets[(stream, group)]
        batch = list(enumerate(self.log[stream]))[start : start + count]
        self.offsets[(stream, group)] = start + len(batch)
        for idx, _ in batch:
            self.pending[(stream, group)][idx] = consumer
        return batch

    def ack(self, stream: str, group: str, idx: int) -> None:
        self.pending[(stream, group)].pop(idx, None)


class RedisStreamsBus:
    def __init__(self, redis: Any) -> None:
        self.r = redis

    def ensure_group(self, stream: str, group: str) -> None:
        try:
            self.r.xgroup_create(stream, group, id="0", mkstream=True)
        except Exception as exc:  # BUSYGROUP: group already exists
            if "BUSYGROUP" not in str(exc):
                raise

    def publish(self, stream: str, msg: dict[str, str]) -> str:
        return str(self.r.xadd(stream, msg))

    def read(
        self, stream: str, group: str, consumer: str, count: int = 10
    ) -> list[tuple[str, dict[str, str]]]:
        resp = self.r.xreadgroup(group, consumer, {stream: ">"}, count=count)
        return [(mid, fields) for _, entries in resp for mid, fields in entries]

    def ack(self, stream: str, group: str, msg_id: str) -> None:
        self.r.xack(stream, group, msg_id)

    def pending_count(self, stream: str, group: str) -> int:
        return int(self.r.xpending(stream, group)["pending"])

    def reclaim(
        self, stream: str, group: str, consumer: str, min_idle_ms: int = 0
    ) -> list[tuple[str, dict[str, str]]]:
        """Take over messages left pending by a crashed consumer."""
        _, entries, *_ = self.r.xautoclaim(
            stream, group, consumer, min_idle_time=min_idle_ms, start_id="0-0"
        )
        return [(mid, fields) for mid, fields in entries]
