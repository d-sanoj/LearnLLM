import datetime as dt
from pathlib import Path

import pytest

from adr_new import create_adr, next_number, slugify

HERE = Path(__file__).parent


def test_slugify():
    assert slugify("Use SQLite, for dev!") == "use-sqlite-for-dev"
    with pytest.raises(ValueError):
        slugify("!!!")


def test_numbers_increase(tmp_path):
    assert next_number(tmp_path) == 1
    first = create_adr(tmp_path, "First decision", today=dt.date(2025, 11, 3))
    second = create_adr(tmp_path, "Second decision", status="Accepted", today=dt.date(2025, 11, 4))
    assert first.name == "0001-first-decision.md"
    assert second.name == "0002-second-decision.md"
    assert "Accepted" in second.read_text()
    assert "2025-11-04" in second.read_text()


def test_existing_record_is_valid_and_numbered_first():
    existing = HERE / "adr" / "0001-record-architecture-decisions.md"
    text = existing.read_text()
    for heading in ("## Status", "## Context", "## Decision", "## Consequences"):
        assert heading in text
    assert next_number(HERE / "adr") == 2
