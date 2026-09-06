import pytest

from balancers import HashRing, LeastConnections, PowerOfTwo, RoundRobin, simulate

NODES = ["a", "b", "c", "d"]


def test_round_robin_cycles() -> None:
    rr = RoundRobin(NODES)
    load = dict.fromkeys(NODES, 0)
    assert [rr.pick(load) for _ in range(5)] == ["a", "b", "c", "d", "a"]


def test_least_connections_beats_round_robin_on_variable_work() -> None:
    rr = simulate(RoundRobin(NODES), NODES)
    lc = simulate(LeastConnections(NODES), NODES)
    p2 = simulate(PowerOfTwo(NODES), NODES)
    assert lc["mean_max"] < rr["mean_max"]
    assert p2["mean_max"] < rr["mean_max"]


def test_ring_deterministic_and_balanced() -> None:
    ring = HashRing(NODES, vnodes=200)
    keys = [f"conversation-{i}" for i in range(8000)]
    counts = {n: 0 for n in NODES}
    for k in keys:
        counts[ring.node_for(k)] += 1
    assert ring.node_for("conversation-1") == HashRing(NODES, vnodes=200).node_for("conversation-1")
    assert max(counts.values()) / min(counts.values()) < 1.3


def test_adding_node_moves_about_one_over_n() -> None:
    ring = HashRing(NODES, vnodes=200)
    keys = [f"k{i}" for i in range(10_000)]
    before = {k: ring.node_for(k) for k in keys}
    ring.add("e")
    moved = sum(before[k] != ring.node_for(k) for k in keys) / len(keys)
    assert moved == pytest.approx(1 / 5, abs=0.05)
    assert all(ring.node_for(k) == "e" for k in keys if before[k] != ring.node_for(k))
