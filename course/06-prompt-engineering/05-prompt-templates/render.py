"""A tiny prompt registry: versioned Jinja2 templates with strict rendering and diffs."""

from __future__ import annotations

import difflib
import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

PROMPTS = Path(__file__).with_name("prompts")
FILE_RE = re.compile(r"^(?P<name>[a-z0-9_]+)_v(?P<major>\d+)\.j2$")
VERSION_RE = re.compile(r"\{#\s*version:\s*(\d+\.\d+\.\d+)\s*#\}")


class PromptRegistry:
    def __init__(self, directory: Path = PROMPTS) -> None:
        self.directory = directory
        self.env = Environment(
            loader=FileSystemLoader(directory),
            undefined=StrictUndefined,
            trim_blocks=True,
            lstrip_blocks=True,
            keep_trailing_newline=True,
        )

    def files(self, name: str) -> dict[str, str]:
        """Map version string -> template file name for one prompt."""
        found = {}
        for path in sorted(self.directory.glob(f"{name}_v*.j2")):
            if FILE_RE.match(path.name):
                match = VERSION_RE.search(path.read_text())
                if not match:
                    raise ValueError(f"{path.name} has no version header")
                found[match.group(1)] = path.name
        return found

    def versions(self, name: str) -> list[str]:
        return sorted(self.files(name), key=lambda v: tuple(int(x) for x in v.split(".")))

    def latest(self, name: str) -> str:
        versions = self.versions(name)
        if not versions:
            raise KeyError(name)
        return versions[-1]

    def render(self, name: str, version: str | None = None, **variables: object) -> str:
        version = version or self.latest(name)
        template = self.env.get_template(self.files(name)[version])
        return template.render(**variables).lstrip("\n")

    def diff(self, name: str, old: str, new: str) -> str:
        a = (self.directory / self.files(name)[old]).read_text().splitlines(keepends=True)
        b = (self.directory / self.files(name)[new]).read_text().splitlines(keepends=True)
        return "".join(difflib.unified_diff(a, b, f"{name}@{old}", f"{name}@{new}"))
