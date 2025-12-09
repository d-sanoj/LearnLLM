"""Create the next numbered Architecture Decision Record from a template."""

from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

TEMPLATE = Path(__file__).with_name("adr_template.md")
NUMBERED = re.compile(r"^(\d{4})-.*\.md$")


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    if not slug:
        raise ValueError("title produces an empty slug")
    return slug


def next_number(directory: Path) -> int:
    numbers = [int(m.group(1)) for p in directory.glob("*.md") if (m := NUMBERED.match(p.name))]
    return max(numbers, default=0) + 1


def create_adr(
    directory: Path, title: str, status: str = "Proposed", today: dt.date | None = None
) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    number = next_number(directory)
    text = TEMPLATE.read_text(encoding="utf-8").format(
        number=number, title=title, date=(today or dt.date.today()).isoformat(), status=status
    )
    path = directory / f"{number:04d}-{slugify(title)}.md"
    path.write_text(text, encoding="utf-8")
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("title")
    parser.add_argument("--dir", type=Path, default=Path("adr"))
    parser.add_argument("--status", default="Proposed")
    args = parser.parse_args()
    print(create_adr(args.dir, args.title, args.status))
