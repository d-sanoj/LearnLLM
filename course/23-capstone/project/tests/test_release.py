import shutil
from pathlib import Path

import pytest

import support_platform
from scripts.release import PROJECT, bump, changelog_versions, check, main, release_notes


def test_bump() -> None:
    assert bump("1.0.0", "patch") == "1.0.1"
    assert bump("1.0.0", "minor") == "1.1.0"
    assert bump("1.4.2", "major") == "2.0.0"
    assert bump("1.0.0-rc.1", "patch") == "1.0.0"
    with pytest.raises(ValueError):
        bump("v1", "patch")


def test_released_metadata_is_consistent(capsys: pytest.CaptureFixture[str]) -> None:
    assert support_platform.__version__ == "1.0.0"
    assert check() == []
    assert main(["notes", "1.0.0"]) == 0
    assert "Kubernetes manifests" in capsys.readouterr().out


def test_changelog_parsing_and_inconsistency(tmp_path: Path) -> None:
    text = (PROJECT / "CHANGELOG.md").read_text()
    assert changelog_versions(text)[0] == ("1.0.0", "2026-10-29")
    assert "LoRA intent router" in release_notes(text, "0.3.0")
    with pytest.raises(KeyError):
        release_notes(text, "9.9.9")
    copy = tmp_path / "project"
    for rel in ("pyproject.toml", "CHANGELOG.md", "src/support_platform/__init__.py"):
        (copy / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(PROJECT / rel, copy / rel)
    init = copy / "src/support_platform/__init__.py"
    init.write_text(init.read_text().replace("1.0.0", "1.0.1"))
    assert check(copy) == ["__version__ does not match pyproject (1.0.0)"]
