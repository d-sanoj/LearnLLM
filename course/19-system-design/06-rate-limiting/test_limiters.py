import fakeredis

from limiters import LeakyBucket, SlidingWindowLog, TokenBucket
from redis_limiter import RedisSlidingWindow


class Clock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


def test_token_bucket_burst_refill_and_refund() -> None:
    clock = Clock()
    tb = TokenBucket(capacity=10, refill_per_s=1, clock=clock)
    assert all(tb.allow("a") for _ in range(10))
    assert not tb.allow("a")
    assert tb.retry_after("a") == 1.0
    clock.t += 3
    assert tb.allow("a", cost=3) and not tb.allow("a")
    tb.refund("a", 2)
    assert tb.allow("a", cost=2)
    assert tb.allow("b", cost=10)  # tenants are independent


def test_token_bucket_variable_token_cost() -> None:
    clock = Clock()
    tpm = TokenBucket(capacity=10_000, refill_per_s=10_000 / 60, clock=clock)
    assert tpm.allow("t", cost=1500 + 1000)  # prompt + max_tokens estimate
    tpm.refund("t", 1000 - 120)  # only 120 output tokens were used
    assert tpm.state["t"][0] == 10_000 - 1500 - 120


def test_leaky_bucket_smooths() -> None:
    clock = Clock()
    lb = LeakyBucket(size=2, leak_per_s=1, clock=clock)
    assert lb.allow("a") and lb.allow("a") and not lb.allow("a")
    clock.t += 1
    assert lb.allow("a") and not lb.allow("a")


def test_sliding_window_no_edge_burst() -> None:
    clock = Clock()
    sw = SlidingWindowLog(limit=3, window_s=60, clock=clock)
    clock.t = 59
    assert all(sw.allow("a") for _ in range(3))
    clock.t = 61  # a fixed window would reset here
    assert not sw.allow("a")
    clock.t = 119.5
    assert sw.allow("a")


def test_redis_sliding_window() -> None:
    clock = Clock()
    r = fakeredis.FakeRedis()
    rl = RedisSlidingWindow(r, limit=2, window_s=10, clock=clock)
    assert rl.allow("acme") and rl.allow("acme") and not rl.allow("acme")
    assert r.zcard("rl:acme") == 2
    assert rl.allow("globex")
    clock.t += 11
    assert rl.allow("acme")
