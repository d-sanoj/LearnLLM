"""Architecture fitness functions run with import-linter."""

import os
import shutil
import sys
from pathlib import Path

import pytest
from importlinter.cli import lint_imports

LESSON = Path(__file__).resolve().parent.parent


def run_linter(root: Path) -> int:
    old_cwd, old_path = os.getcwd(), list(sys.path)
    os.chdir(root)
    sys.path.insert(0, str(root))
    try:
        for name in [m for m in sys.modules if m == "supportapp" or m.startswith("supportapp.")]:
            del sys.modules[name]
        return lint_imports(config_filename=str(root / ".importlinter"), no_cache=True)
    finally:
        os.chdir(old_cwd)
        sys.path[:] = old_path


def test_layer_contracts_hold() -> None:
    assert run_linter(LESSON) == 0


def test_forbidden_import_is_caught(tmp_path: Path) -> None:
    copy = tmp_path / "proj"
    shutil.copytree(LESSON / "supportapp", copy / "supportapp")
    shutil.copy(LESSON / ".importlinter", copy / ".importlinter")
    bad = copy / "supportapp" / "domain" / "tickets.py"
    bad.write_text("import sqlite3\n" + bad.read_text())
    assert run_linter(copy) == 1


@pytest.mark.parametrize("upward", ["supportapp.api.handlers"])
def test_upward_import_is_caught(tmp_path: Path, upward: str) -> None:
    copy = tmp_path / "proj"
    shutil.copytree(LESSON / "supportapp", copy / "supportapp")
    shutil.copy(LESSON / ".importlinter", copy / ".importlinter")
    svc = copy / "supportapp" / "service" / "resolve.py"
    svc.write_text(svc.read_text() + f"\nimport {upward}  # noqa: E402,F401\n")
    assert run_linter(copy) == 1
