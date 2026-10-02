"""Validate model cards and datasheets kept in the repository."""

from __future__ import annotations

import re
from pathlib import Path

MODEL_CARD_SECTIONS = [
    "Model details",
    "Intended use",
    "Out-of-scope uses",
    "Factors",
    "Metrics",
    "Evaluation data",
    "Ethical considerations",
    "Caveats and recommendations",
]
DATASHEET_SECTIONS = [
    "Motivation",
    "Composition",
    "Collection process",
    "Preprocessing",
    "Uses",
    "Distribution",
    "Maintenance",
]


def sections(markdown: str) -> dict[str, str]:
    parts = re.split(r"^## +(.+)$", markdown, flags=re.M)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def metric_rows(body: str) -> list[dict[str, str]]:
    rows = [r for r in body.splitlines() if r.startswith("|")]
    if len(rows) < 3:
        return []
    header = [c.strip().lower() for c in rows[0].strip("|").split("|")]
    return [
        dict(zip(header, [c.strip() for c in r.strip("|").split("|")], strict=False))
        for r in rows[2:]
    ]


def validate(model_card: str, datasheet: str) -> list[str]:
    errors = []
    mc, ds = sections(model_card), sections(datasheet)
    errors += [f"model card: missing section '{s}'" for s in MODEL_CARD_SECTIONS if not mc.get(s)]
    errors += [f"datasheet: missing section '{s}'" for s in DATASHEET_SECTIONS if not ds.get(s)]
    if not re.search(r"contact: \S+@\S+", mc.get("Model details", "")):
        errors.append("model card: add a contact email in Model details")
    if mc.get("Out-of-scope uses", "").count("- ") < 1:
        errors.append("model card: list out-of-scope uses as bullets")
    rows = metric_rows(mc.get("Metrics", ""))
    if not any(r.get("group", "all") != "all" for r in rows):
        errors.append("model card: report metrics per group, not only overall")
    title = re.search(r"^# Datasheet: (\S+)", datasheet, flags=re.M)
    described = title.group(1) if title else None
    for r in rows:
        if r.get("dataset") != described:
            errors.append(f"model card: metric dataset '{r.get('dataset')}' has no datasheet")
    return errors


def validate_folder(folder: Path) -> list[str]:
    return validate((folder / "MODEL_CARD.md").read_text(), (folder / "DATASHEET.md").read_text())
