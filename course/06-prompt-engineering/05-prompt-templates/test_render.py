import pytest
from jinja2 import UndefinedError

from render import PromptRegistry

VARS = {"labels": ["access", "hardware"], "ticket": "Printer jammed", "company": "Acme"}


@pytest.fixture
def registry():
    return PromptRegistry()


def test_versions_parsed_from_headers(registry):
    assert registry.versions("triage") == ["1.0.0", "1.1.0"]
    assert registry.latest("triage") == "1.1.0"


def test_render_specific_and_latest(registry):
    v1 = registry.render("triage", "1.0.0", **VARS)
    assert "one of: access, hardware." in v1 and v1.rstrip().endswith("Printer jammed")
    v2 = registry.render("triage", **VARS)
    assert "- access\n- hardware\n" in v2 and "<ticket>\nPrinter jammed\n</ticket>" in v2
    assert "version" not in v2


def test_missing_variable_is_an_error(registry):
    with pytest.raises(UndefinedError):
        registry.render("triage", "1.1.0", labels=["a"], ticket="t")


def test_diff_shows_changes(registry):
    diff = registry.diff("triage", "1.0.0", "1.1.0")
    assert diff.startswith("--- triage@1.0.0")
    assert '+If none fits, answer "other".' in diff


def test_unknown_prompt_and_missing_header(tmp_path):
    (tmp_path / "x_v1.j2").write_text("no header")
    reg = PromptRegistry(tmp_path)
    with pytest.raises(ValueError):
        reg.versions("x")
    with pytest.raises(KeyError):
        reg.latest("missing")
