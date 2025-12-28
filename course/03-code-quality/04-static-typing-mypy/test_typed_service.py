import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from typed_service import display_name, email_domain, find_user, total_length

HERE = Path(__file__).parent


def mypy(target: Path, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "mypy",
            "--config-file",
            str(HERE / "mypy.ini"),
            "--cache-dir",
            str(cwd / ".mc"),
            str(target),
        ],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def test_runtime_behaviour():
    assert display_name(1) == "Ada" and display_name(99) == "unknown"
    assert email_domain(find_user(1)) == "example.com"  # type: ignore[arg-type]
    assert total_length(["ab", "c"]) == 3
    with pytest.raises(ValueError):
        email_domain(find_user(2))  # type: ignore[arg-type]


def test_good_file_is_clean_under_strict(tmp_path):
    shutil.copy(HERE / "typed_service.py", tmp_path / "typed_service.py")
    result = mypy(tmp_path / "typed_service.py", tmp_path)
    assert result.returncode == 0, result.stdout


def test_bad_file_produces_expected_error_codes(tmp_path):
    shutil.copy(HERE / "typed_service.py", tmp_path / "typed_service.py")
    shutil.copy(HERE / "bad_types.py.txt", tmp_path / "bad_types.py")
    result = mypy(tmp_path / "bad_types.py", tmp_path)
    codes = set(re.findall(r"\[([a-z-]+)\]", result.stdout))
    assert result.returncode == 1
    assert {"arg-type", "return-value", "union-attr", "attr-defined"} <= codes
