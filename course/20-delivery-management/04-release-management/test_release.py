from pathlib import Path

import pytest

from release import Version, classify, next_version, render


def test_precedence_examples_from_spec() -> None:
    chain = [
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-alpha.beta",
        "1.0.0-beta",
        "1.0.0-beta.2",
        "1.0.0-beta.11",
        "1.0.0-rc.1",
        "1.0.0",
    ]
    versions = [Version.parse(v) for v in chain]
    assert versions == sorted(versions)
    assert Version.parse("2.0.0") > Version.parse("1.10.0") > Version.parse("1.9.9")
    assert str(Version.parse("1.2.3+build.7")) == "1.2.3"
    with pytest.raises(ValueError):
        Version.parse("01.2.3")


def test_classify_and_bumps() -> None:
    assert classify("feat(triage): add confidence") == ("feat", "add confidence", False)
    assert classify("fix!: change error schema")[2]
    assert classify("refactor: x\n\nBREAKING CHANGE: removed /v0")[2]
    assert next_version("1.2.0", ["fix: a", "docs: b"]) == "1.2.1"
    assert next_version("1.2.0", ["fix: a", "feat: b"]) == "1.3.0"
    assert next_version("1.2.0", ["feat!: new schema"]) == "2.0.0"
    assert next_version("0.4.2", ["feat!: new schema"]) == "0.5.0"
    assert next_version("1.2.0", ["docs: only"]) == "1.2.0"


def test_render_section_and_changelog_format() -> None:
    text = render(
        "1.3.0", "2026-09-20", ["feat: streaming answers", "fix: 504 on timeouts", "chore: deps"]
    )
    assert (
        text
        == "## [1.3.0] - 2026-09-20\n\n### Added\n- Streaming answers.\n\n### Fixed\n- 504 on timeouts.\n"
    )
    changelog = (Path(__file__).parent / "CHANGELOG.md").read_text()
    released = [
        line.split("]")[0][4:]
        for line in changelog.splitlines()
        if line.startswith("## [") and "Unreleased" not in line
    ]
    assert [Version.parse(v) for v in released] == sorted(
        (Version.parse(v) for v in released), reverse=True
    )
