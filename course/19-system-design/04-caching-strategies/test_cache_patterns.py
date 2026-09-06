from cache_patterns import CacheAside, LRUCache, SlowStore, WriteThrough, zipf_hit_rate


def test_lru_eviction_order() -> None:
    c = LRUCache(2)
    c.set("a", 1)
    c.set("b", 2)
    c.get("a")
    c.set("c", 3)
    assert c.get("b") is None and c.get("a") == 1 and c.get("c") == 3


def test_ttl() -> None:
    now = [0.0]
    c = LRUCache(10, ttl=5, clock=lambda: now[0])
    c.set("k", "v")
    now[0] = 4
    assert c.get("k") == "v"
    now[0] = 10
    assert c.get("k") is None


def test_cache_aside_invalidates_and_write_through_updates() -> None:
    store = SlowStore()
    store.write("t1", "open")
    aside = CacheAside(LRUCache(10), store)
    assert aside.get("t1") == "open" and aside.get("t1") == "open"
    assert store.reads == 1
    aside.put("t1", "resolved")
    assert aside.get("t1") == "resolved" and store.reads == 2
    wt = WriteThrough(LRUCache(10), store)
    wt.put("t2", "open")
    assert wt.get("t2") == "open" and store.reads == 2


def test_hit_rate_grows_with_size_and_skew() -> None:
    small, large = zipf_hit_rate(100), zipf_hit_rate(1000)
    assert small < large
    assert large > 0.6  # 10% of items serve most requests
    assert zipf_hit_rate(100, skew=0.6) < small
