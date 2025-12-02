"""Convert the code cells of a Jupyter notebook (plain JSON) into a Python script."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def _source(cell: dict[str, Any]) -> list[str]:
    src = cell.get("source", [])
    text = src if isinstance(src, str) else "".join(src)
    return text.splitlines()


def notebook_to_script(nb: dict[str, Any]) -> str:
    out: list[str] = []
    for cell in nb.get("cells", []):
        kind = cell.get("cell_type")
        if kind == "markdown":
            out.extend(f"# {line}".rstrip() for line in _source(cell))
            out.append("")
        elif kind == "code":
            for line in _source(cell):
                if line.lstrip().startswith(("%", "!")):
                    out.append(f"# (skipped magic) {line}")
                else:
                    out.append(line)
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def convert_file(path: Path) -> str:
    return notebook_to_script(json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: notebook_to_script.py NOTEBOOK.ipynb")
    sys.stdout.write(convert_file(Path(sys.argv[1])))
