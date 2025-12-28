import pytest

from scaffold import check_layout, package_name, scaffold


def test_package_name_normalisation():
    assert package_name("Ticket Triage-Service") == "ticket_triage_service"
    for bad in ("123", "!!!"):
        with pytest.raises(ValueError):
            package_name(bad)


def test_scaffold_creates_expected_tree(tmp_path):
    target = scaffold(tmp_path, "support-bot")
    assert (target / "src" / "support_bot" / "__init__.py").is_file()
    assert (target / "tests" / "__init__.py").is_file()
    assert ".env" in (target / ".gitignore").read_text().splitlines()
    assert check_layout(target) == []


def test_scaffold_refuses_to_overwrite(tmp_path):
    scaffold(tmp_path, "svc")
    with pytest.raises(FileExistsError):
        scaffold(tmp_path, "svc")


def test_check_layout_reports_missing(tmp_path):
    (tmp_path / "src").mkdir()
    missing = check_layout(tmp_path)
    assert "tests" in missing and "README.md" in missing
    assert "src" not in missing
