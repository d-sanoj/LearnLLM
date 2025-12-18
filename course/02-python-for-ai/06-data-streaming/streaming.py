"""Lazy JSONL pipelines with generators."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Iterator
from itertools import batched
from pathlib import Path
from typing import Any

Record = dict[str, Any]


def read_jsonl(lines: Iterable[str]) -> Iterator[Record]:
    for number, line in enumerate(lines, start=1):
        line = line.strip()
        if not line:
            continue
        try:
            yield json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"line {number}: invalid JSON ({exc.msg})") from exc


def read_file(path: Path) -> Iterator[Record]:
    with path.open(encoding="utf-8") as handle:
        yield from read_jsonl(handle)


def where(records: Iterable[Record], predicate: Callable[[Record], bool]) -> Iterator[Record]:
    return (r for r in records if predicate(r))


def in_batches(records: Iterable[Record], size: int) -> Iterator[list[Record]]:
    if size < 1:
        raise ValueError("size must be >= 1")
    for group in batched(records, size):
        yield list(group)


def write_jsonl(path: Path, records: Iterable[Record]) -> int:
    count = 0
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1
    return count
