from pathlib import Path

import pytest

from loaders import load_any

HERE = Path(__file__).parent


def test_pdf_one_document_per_page() -> None:
    docs = load_any(HERE / "sample.pdf")
    assert [d.metadata["page"] for d in docs] == [1, 2]
    assert "three days per week" in docs[0].text
    assert "laptop" in docs[1].text


def test_html_drops_boilerplate() -> None:
    (doc,) = load_any(HERE / "sample.html")
    assert doc.metadata["title"] == "Office Guide"
    assert "08:00" in doc.text
    assert "tracking" not in doc.text
    assert "Home" not in doc.text
    assert "font-family" not in doc.text


def test_text_and_markdown(tmp_path: Path) -> None:
    p = tmp_path / "notes.md"
    p.write_text("# Title\n\nBody", encoding="utf-8")
    (doc,) = load_any(p)
    assert doc.metadata == {"source": "notes.md", "format": "markdown"}


def test_unknown_format(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="unsupported"):
        load_any(tmp_path / "x.xlsx")
