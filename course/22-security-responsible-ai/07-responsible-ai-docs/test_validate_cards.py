from pathlib import Path

from validate_cards import metric_rows, sections, validate, validate_folder

HERE = Path(__file__).parent
CARD, SHEET = (HERE / "MODEL_CARD.md").read_text(), (HERE / "DATASHEET.md").read_text()


def test_real_documents_valid() -> None:
    assert validate_folder(HERE) == []
    rows = metric_rows(sections(CARD)["Metrics"])
    assert {r["group"] for r in rows} >= {"language=en", "language=es"}


def test_missing_sections_and_evidence() -> None:
    card = CARD.replace("## Out-of-scope uses", "## Notes").replace(
        "contact: ai-platform@example.com", "contact: TBD"
    )
    errors = "\n".join(validate(card, SHEET.replace("## Maintenance", "## Later")))
    assert "missing section 'Out-of-scope uses'" in errors
    assert "datasheet: missing section 'Maintenance'" in errors
    assert "contact email" in errors


def test_overall_only_metrics_and_unknown_dataset() -> None:
    lines = [ln for ln in CARD.splitlines() if "language=" not in ln and "tier=" not in ln]
    card = "\n".join(lines).replace(
        "| all | 0.91 | triage-eval-2026-09 |", "| all | 0.91 | internal-set |"
    )
    errors = "\n".join(validate(card, SHEET))
    assert "per group" in errors and "'internal-set' has no datasheet" in errors
