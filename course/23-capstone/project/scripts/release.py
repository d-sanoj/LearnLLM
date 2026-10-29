"""Release helper: version consistency checks, SemVer bumps and release notes from the changelog."""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?$")


def bump(version: str, part: str) -> str:
    m = SEMVER.match(version)
    if not m:
        raise ValueError(f"not a SemVer version: {version}")
    major, minor, patch = (int(x) for x in m.groups()[:3])
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    if part == "patch":
        return f"{major}.{minor}.{patch + 1}" if not m.group(4) else f"{major}.{minor}.{patch}"
    raise ValueError(f"unknown part {part}")


def changelog_versions(text: str) -> list[tuple[str, str]]:
    return re.findall(r"^## \[(\d+\.\d+\.\d+[^\]]*)\] - (\d{4}-\d{2}-\d{2})$", text, flags=re.M)


def release_notes(text: str, version: str) -> str:
    m = re.search(
        rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", text, flags=re.M | re.S
    )
    if not m:
        raise KeyError(f"no changelog entry for {version}")
    return m.group(1).strip()


def check(project: Path = PROJECT) -> list[str]:
    errors = []
    pyproject = tomllib.loads((project / "pyproject.toml").read_text())["project"]["version"]
    init = re.search(
        r'__version__ = "([^"]+)"', (project / "src/support_platform/__init__.py").read_text()
    )
    versions = changelog_versions((project / "CHANGELOG.md").read_text())
    if not init or init.group(1) != pyproject:
        errors.append(f"__version__ does not match pyproject ({pyproject})")
    if not versions or versions[0][0] != pyproject:
        errors.append(f"newest changelog entry is not {pyproject}")
    if [v for v, _ in versions] != sorted(
        {v for v, _ in versions}, key=lambda v: tuple(map(int, v.split(".")[:3])), reverse=True
    ):
        errors.append("changelog versions are not in descending order or contain duplicates")
    if not SEMVER.match(pyproject):
        errors.append(f"{pyproject} is not SemVer")
    return errors


def main(argv: list[str]) -> int:
    if argv[:1] == ["check"]:
        errors = check()
        print("\n".join(errors) or "release metadata consistent")
        return 1 if errors else 0
    if argv[:1] == ["notes"] and len(argv) == 2:
        print(release_notes((PROJECT / "CHANGELOG.md").read_text(), argv[1]))
        return 0
    print("usage: release.py check | notes <version>")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
