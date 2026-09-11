import numpy as np
import pytest

from partitioning import (
    Directory,
    ReplicatedStore,
    TenantVectorIndex,
    hash_partition,
    range_partition,
    skew,
)


def test_hash_vs_range_skew() -> None:
    keys = [f"user{i:05d}" for i in range(4000)]
    hashed = [hash_partition(k, 4) for k in keys]
    ranged = [range_partition(k, ["user01000", "user02000", "user03000"]) for k in keys]
    assert skew(hashed, 4) < 1.1
    assert skew(ranged, 4) == pytest.approx(1.0)
    alpha = [range_partition(k, ["g", "n", "t"]) for k in ["apple", "banana", "cherry", "zebra"]]
    assert alpha == [0, 0, 0, 3]


def test_directory_moves_tenant() -> None:
    d = Directory(shards=8)
    s = d.shard_for("acme")
    assert d.shard_for("acme") == s
    d.move("acme", (s + 1) % 8)
    assert d.shard_for("acme") == (s + 1) % 8


def test_stale_follower_reads_and_quorum() -> None:
    store = ReplicatedStore(n=3, lag_ticks=2)
    store.write("t1", "open")
    store.advance(2)
    store.write("t1", "resolved", w=1)
    assert store.read("t1", 0) == "resolved"
    assert store.read("t1", 2) == "open"  # stale follower
    assert store.quorum_read("t1", r=2) == "open"  # W + R = 3, not > N: no guarantee
    store.write("t1", "reopened", w=2)
    assert store.quorum_read("t1", r=2) == "reopened"  # W + R = 4 > 3: overlap guaranteed
    store.advance(2)
    assert store.read("t1", 2) == "reopened"


def test_tenant_vector_isolation() -> None:
    idx = TenantVectorIndex()
    idx.add("acme", "acme-refunds", np.array([1.0, 0.0]))
    idx.add("globex", "globex-refunds", np.array([1.0, 0.01]))
    assert idx.search("acme", np.array([1.0, 0.0])) == ["acme-refunds"]
    with pytest.raises(PermissionError):
        idx.search(None, np.array([1.0, 0.0]))
    assert idx.search("initech", np.array([1.0, 0.0])) == []
