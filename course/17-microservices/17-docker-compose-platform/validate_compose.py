"""Static validation of the platform's Compose file."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

PUBLIC = {"gateway"}
SECRET_KEYS = re.compile(r"(TOKEN|KEY|SECRET|PASSWORD)", re.I)


def load(path: str | Path) -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load(
        Path(path).read_text()
    )  # resolves YAML anchors and merge keys
    return doc
