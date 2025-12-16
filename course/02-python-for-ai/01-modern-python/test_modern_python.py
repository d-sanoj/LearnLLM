import dataclasses
from pathlib import Path

import pytest

from modern_python import DocMeta, Kind, classify, describe, largest, scan


@pytest.fixture
def tree(tmp_path: Path) -> Path:
    (tmp_path / "a.md").write_text("# hi")
    (tmp_path / "b.txt").write_text("hello world")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "c.py").write_text("print(1)")
    (tmp_path / ".hidden").mkdir()
    (tmp_path / ".hidden" / "d.md").write_text("secret")
    (tmp_path / "e.bin").write_bytes(b"\x00")
    return tmp_path


def test_classify_is_case_insensitive():
    assert classify(Path("README.MD")) is Kind.MARKDOWN
    assert classify(Path("x.unknown")) is Kind.OTHER


def test_scan_skips_hidden_and_sorts(tree):
    names = [d.name for d in scan(tree)]
    assert names == ["a.md", "b.txt", "e.bin", "c.py"]  # sorted by path; hidden dir skipped


def test_describe_uses_pattern_matching(tree):
    docs = {d.name: d for d in scan(tree)}
    assert describe(docs["a.md"]).startswith("a.md: markdown")
    assert "python source" in describe(docs["c.py"])
    assert describe(docs["e.bin"]) == "e.bin: unrecognised file"


def test_docmeta_is_frozen_and_slotted():
    doc = DocMeta(Path("x.md"), Kind.MARKDOWN, 3)
    with pytest.raises(dataclasses.FrozenInstanceError):
        doc.size_bytes = 5  # type: ignore[misc]
    assert not hasattr(doc, "__dict__")


def test_largest(tree):
    assert largest(scan(tree)).name == "b.txt"
    assert largest([]) is None
