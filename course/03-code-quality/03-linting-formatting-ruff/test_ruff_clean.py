import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
CONFIG = HERE / "ruff.toml"


def ruff(*args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "ruff", *args, "--config", str(CONFIG), "--no-cache"],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def prepare(tmp_path: Path) -> Path:
    target = tmp_path / "bad_style.py"
    shutil.copy(HERE / "bad_style.py.txt", target)
    return target


def codes(output: str) -> set[str]:
    import json

    return {item["code"] for item in json.loads(output)}


def test_bad_file_triggers_expected_rules(tmp_path):
    prepare(tmp_path)
    result = ruff("check", ".", "--output-format", "json", cwd=tmp_path)
    found = codes(result.stdout)
    assert {"F401", "I001", "B006", "E711", "UP035"} <= found


def test_autofix_removes_fixable_rules(tmp_path):
    target = prepare(tmp_path)
    ruff("check", ".", "--fix", "--unsafe-fixes", cwd=tmp_path)
    remaining = codes(ruff("check", ".", "--output-format", "json", cwd=tmp_path).stdout)
    assert "F401" not in remaining and "I001" not in remaining
    assert "import os" not in target.read_text()


def test_formatter_changes_bad_file(tmp_path):
    target = prepare(tmp_path)
    before = target.read_text()
    ruff("format", ".", cwd=tmp_path)
    assert target.read_text() != before


def test_this_lesson_is_clean():
    result = ruff("check", ".", cwd=HERE)
    assert result.returncode == 0, result.stdout
