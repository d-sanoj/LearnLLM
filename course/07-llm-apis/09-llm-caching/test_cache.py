from cache import ResponseCache, cache_key, cached_complete

MSGS = [{"role": "user", "content": "How do I reset my password?"}]


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class CountingLLM:
    def __init__(self):
        self.calls = 0

    def __call__(self, **kwargs):
        self.calls += 1
        return f"answer {self.calls}"


def test_key_depends_on_everything_but_not_dict_order():
    assert cache_key("m", MSGS, temperature=0, top_p=1) == cache_key(
        "m", MSGS, top_p=1, temperature=0
    )
    assert cache_key("m", MSGS) != cache_key("m2", MSGS)
    assert cache_key("m", MSGS, temperature=0) != cache_key("m", MSGS, temperature=0.5)


def test_hits_avoid_calls_and_stats_track_rate():
    cache, llm = ResponseCache(), CountingLLM()
    assert cached_complete(cache, llm, "m", MSGS) == "answer 1"
    assert cached_complete(cache, llm, "m", MSGS) == "answer 1"
    assert llm.calls == 1
    assert cache.stats.hit_rate == 0.5


def test_ttl_expiry():
    clock = Clock()
    cache, llm = ResponseCache(ttl_s=60, clock=clock), CountingLLM()
    cached_complete(cache, llm, "m", MSGS)
    clock.now = 61
    assert cached_complete(cache, llm, "m", MSGS) == "answer 2"


def test_lru_eviction():
    cache = ResponseCache(max_entries=2)
    cache.put("a", "1")
    cache.put("b", "2")
    cache.get("a")
    cache.put("c", "3")
    assert cache.get("b") is None and cache.get("a") == "1" and len(cache) == 2


def test_nondeterministic_requests_bypass_cache_by_default():
    cache, llm = ResponseCache(), CountingLLM()
    cached_complete(cache, llm, "m", MSGS, temperature=0.8)
    cached_complete(cache, llm, "m", MSGS, temperature=0.8)
    assert llm.calls == 2 and len(cache) == 0
    cached_complete(cache, llm, "m", MSGS, temperature=0.8, allow_nondeterministic=True)
    assert len(cache) == 1
