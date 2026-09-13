"""A Kanban board with WIP limits and flow metrics, and sprint planning from a backlog."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from statistics import mean
from typing import Any

import yaml

PRIORITY = {"must": 0, "should": 1, "could": 2, "wont": 3}


class WipLimitExceeded(RuntimeError):
    pass


@dataclass
class Board:
    columns: list[str]
    wip: dict[str, int]
    cards: dict[str, str] = field(default_factory=dict)  # card -> column
    history: dict[str, list[tuple[str, float]]] = field(default_factory=dict)

    def add(self, card: str, day: float) -> None:
        self.cards[card] = self.columns[0]
        self.history[card] = [(self.columns[0], day)]

    def count(self, column: str) -> int:
        return sum(1 for c in self.cards.values() if c == column)

    def move(self, card: str, column: str, day: float) -> None:
        limit = self.wip.get(column)
        if limit is not None and self.count(column) >= limit:
            raise WipLimitExceeded(
                f"{column} is at its WIP limit of {limit}: finish something first"
            )
        self.cards[card] = column
        self.history[card].append((column, day))

    def cycle_times(self, start: str = "doing", end: str = "done") -> dict[str, float]:
        out = {}
        for card, moves in self.history.items():
            started = next((d for c, d in moves if c == start), None)
            finished = next((d for c, d in moves if c == end), None)
            if started is not None and finished is not None:
                out[card] = finished - started
        return out

    def throughput(self, days: float, end: str = "done") -> float:
        done = sum(1 for moves in self.history.values() if any(c == end for c, _ in moves))
        return done / days * 7  # per week


def load_backlog(path: str | Path) -> list[dict[str, Any]]:
    data = yaml.safe_load(Path(path).read_text())
    stories = []
    for epic in data["epics"]:
        for s in epic["stories"]:
            stories.append({**s, "epic": epic["id"], "milestone": epic["milestone"]})
    return sorted(stories, key=lambda s: (PRIORITY[s["priority"]], s["milestone"]))


def plan_sprint(backlog: list[dict[str, Any]], velocity: int) -> tuple[list[str], int]:
    """Take items in priority order; skip ones that don't fit but keep looking for smaller ones."""
    chosen, used = [], 0
    for s in backlog:
        if used + s["points"] <= velocity:
            chosen.append(s["id"])
            used += s["points"]
    return chosen, used


def mean_cycle_time(board: Board) -> float:
    times = board.cycle_times()
    return mean(times.values()) if times else 0.0
