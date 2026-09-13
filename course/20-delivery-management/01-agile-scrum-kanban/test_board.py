from pathlib import Path

import pytest

from board import Board, WipLimitExceeded, load_backlog, mean_cycle_time, plan_sprint

BACKLOG = load_backlog(Path(__file__).with_name("backlog.yaml"))


def test_wip_limit_enforced() -> None:
    b = Board(["todo", "doing", "review", "done"], wip={"doing": 2, "review": 1})
    for c in "abc":
        b.add(c, 0)
    b.move("a", "doing", 1)
    b.move("b", "doing", 1)
    with pytest.raises(WipLimitExceeded):
        b.move("c", "doing", 1)
    b.move("a", "review", 3)
    b.move("c", "doing", 3)
    assert b.count("doing") == 2


def test_flow_metrics() -> None:
    b = Board(["todo", "doing", "done"], wip={})
    for c, (s, e) in {"a": (1, 3), "b": (2, 7), "c": (4, 5)}.items():
        b.add(c, 0)
        b.move(c, "doing", s)
        b.move(c, "done", e)
    assert b.cycle_times() == {"a": 2, "b": 5, "c": 1}
    assert mean_cycle_time(b) == pytest.approx(8 / 3)
    assert b.throughput(days=14) == 1.5


def test_backlog_from_charter() -> None:
    assert all(s["acceptance"] for s in BACKLOG if s["priority"] == "must")
    assert [s["priority"] for s in BACKLOG] == sorted(
        (s["priority"] for s in BACKLOG), key=["must", "should", "could"].index
    )
    sprint, used = plan_sprint(BACKLOG, velocity=13)
    assert sprint == ["S1", "S2", "S3"] and used == 13
