"""Report the Python interpreter and package versions in use."""

from __future__ import annotations

import platform
import sys
from importlib import metadata

MIN_PYTHON = (3, 11)


def python_ok(version: tuple[int, int] | None = None, minimum: tuple[int, int] = MIN_PYTHON) -> bool:
    """Return True if ``version`` (default: this interpreter) meets ``minimum``."""
    current = version if version is not None else sys.version_info[:2]
    return tuple(current) >= tuple(minimum)


def package_version(name: str) -> str | None:
    """Installed version of ``name`` or None when it is not installed."""
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def report(packages: list[str]) -> dict[str, str | None]:
    info: dict[str, str | None] = {
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "system": f"{platform.system()} {platform.machine()}",
    }
    for pkg in packages:
        info[pkg] = package_version(pkg)
    return info


def main(argv: list[str]) -> int:
    for key, value in report(argv).items():
        print(f"{key:>16}: {value if value is not None else 'NOT INSTALLED'}")
    return 0 if python_ok() else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
