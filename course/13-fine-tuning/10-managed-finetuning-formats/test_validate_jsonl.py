import json
from pathlib import Path

import pytest

from validate_jsonl import estimate_cost, validate


def good_row(i: int) -> dict[str, object]:
    return {
        "messages": [
            {"role": "system", "content": "Be brief."},
            {"role": "user", "content": f"Question {i}?"},
            {"role": "assistant", "content": f"Answer {i}."},
        ]
    }


def write(tmp_path: Path, rows: list[object]) -> Path:
    p = tmp_path / "train.jsonl"
    p.write_text("\n".join(r if isinstance(r, str) else json.dumps(r) for r in rows))
    return p


def test_valid_file(tmp_path: Path) -> None:
    r = validate(write(tmp_path, [good_row(i) for i in range(12)]))
    assert r.ok and r.examples == 12 and r.tokens > 0


def test_errors_with_line_numbers(tmp_path: Path) -> None:
    rows: list[object] = [good_row(i) for i in range(10)]
    rows += [
        "{broken",
        {"prompt": "old format"},
        {"messages": [{"role": "user", "content": "hi"}]},
        {"messages": [{"role": "robot", "content": "x"}, {"role": "assistant", "content": "y"}]},
        {"messages": [{"role": "user", "content": ""}, {"role": "assistant", "content": "y"}]},
    ]
    r = validate(write(tmp_path, rows))
    assert r.errors == [
        "line 11: invalid JSON",
        "line 12: missing 'messages' list",
        "line 13: no assistant message",
        "line 14: unknown role 'robot'",
        "line 15: empty or non-string content",
    ]


def test_too_few_and_too_long(tmp_path: Path) -> None:
    long_row = {
        "messages": [{"role": "user", "content": "x" * 400}, {"role": "assistant", "content": "y"}]
    }
    r = validate(write(tmp_path, [long_row]), max_tokens=50)
    assert any("exceeds 50" in e for e in r.errors)
    assert r.errors[-1] == "only 1 valid examples; need at least 10"


def test_cost() -> None:
    assert estimate_cost(500_000, 3, 8.0) == pytest.approx(12.0)
