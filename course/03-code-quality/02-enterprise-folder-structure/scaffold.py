"""Generate and check a standard service repository layout."""

from __future__ import annotations

import re
from pathlib import Path

REQUIRED_DIRS = ("src", "tests", "docs", "scripts", "configs", "infra")
GITIGNORE = ".venv/\n__pycache__/\n*.pyc\n.env\n.pytest_cache/\n.mypy_cache/\n.ruff_cache/\ndist/\n"


def package_name(project: str) -> str:
    name = re.sub(r"[^a-z0-9]+", "_", project.lower()).strip("_")
    if not name or name[0].isdigit():
        raise ValueError(f"cannot derive a package name from {project!r}")
    return name


def scaffold(root: Path, project: str) -> Path:
    """Create ``root/project`` with the standard layout; never overwrite."""
    target = root / project
    if target.exists():
        raise FileExistsError(target)
    pkg = package_name(project)
    for sub in REQUIRED_DIRS:
        (target / sub).mkdir(parents=True)
    (target / "src" / pkg).mkdir()
    (target / "src" / pkg / "__init__.py").write_text(f'"""{project}."""\n')
    (target / "tests" / "__init__.py").write_text("")
    (target / "README.md").write_text(f"# {project}\n\nDescribe the service here.\n")
    (target / ".gitignore").write_text(GITIGNORE)
    (target / ".env.example").write_text("# Copy to .env and fill in; never commit .env\n")
    return target


def check_layout(path: Path) -> list[str]:
    """Return the required items missing from ``path``."""
    missing = [d for d in REQUIRED_DIRS if not (path / d).is_dir()]
    missing += [f for f in ("README.md", ".gitignore") if not (path / f).is_file()]
    return missing


if __name__ == "__main__":
    import sys

    print(scaffold(Path.cwd(), sys.argv[1]))
