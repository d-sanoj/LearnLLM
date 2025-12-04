from pathlib import Path

import verify_lessons as vl


def make_lesson(root: Path, name: str, passing: bool) -> Path:
    d = root / "mod" / name
    d.mkdir(parents=True)
    (d / "README.md").write_text("# x\n")
    body = "def test_x():\n    assert True\n" if passing else "def test_x():\n    assert False\n"
    (d / "test_x.py").write_text(body)
    return d


def test_find_lessons_requires_readme_and_tests(tmp_path):
    make_lesson(tmp_path, "01-a", True)
    (tmp_path / "mod" / "02-docs-only").mkdir()
    (tmp_path / "mod" / "02-docs-only" / "README.md").write_text("# docs\n")
    found = vl.find_lessons(tmp_path)
    assert [p.name for p in found] == ["01-a"]


def test_verify_runs_each_lesson_twice(tmp_path):
    make_lesson(tmp_path, "01-a", True)
    results = vl.verify(tmp_path, runs=2)
    assert list(results.values()) == [[True, True]]


def test_main_exit_code_reflects_failure(tmp_path, capsys):
    make_lesson(tmp_path, "01-ok", True)
    assert vl.main(["--course", str(tmp_path), "--runs", "1"]) == 0
    make_lesson(tmp_path, "02-bad", False)
    assert vl.main(["--course", str(tmp_path), "--runs", "1"]) == 1
    assert "FAIL" in capsys.readouterr().out
