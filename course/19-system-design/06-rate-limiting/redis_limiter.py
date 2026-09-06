"""Sliding-window limiter on a Redis sorted set, atomic across gateway replicas."""

from __future__ import annotations

import time
import uuid
from collections.abc import Callable
from typing import Any


class RedisSlidingWindow:
    def __init__(
        self, redis: Any, limit: int, window_s: float, clock: Callable[[], float] = time.time
    ) -> None:
        self.r, self.limit, self.window_s, self.clock = redis, limit, window_s, clock

    def allow(self, tenant: str) -> bool:
        key = f"rl:{tenant}"
        now = self.clock()
        member = f"{now}:{uuid.uuid4().hex}"
        pipe = self.r.pipeline(transaction=True)
        pipe.zremrangebyscore(key, 0, now - self.window_s)
        pipe.zadd(key, {member: now})
        pipe.zcard(key)
        pipe.expire(key, int(self.window_s) + 1)
        _, _, count, _ = pipe.execute()
        if count > self.limit:
            self.r.zrem(key, member)  # do not count rejected requests
            return False
        return True
