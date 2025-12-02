import pytest

from commit_msg_check import check, main


@pytest.mark.parametrize(
    "msg",
    ["feat: add retriever", "fix(rag): handle empty query", "docs(course)!: rename modules", "test(api): cover 404"],
)
def test_valid(msg):
    assert check(msg) == []


@pytest.mark.parametrize("msg", ["", "update stuff", "Feat: caps", "feat:missing space", "feat(): empty scope", "wip: nope"])
def test_invalid(msg):
    assert check(msg)


def test_too_long():
    assert any("max" in p for p in check("feat: " + "x" * 80))


def test_only_first_line_checked():
    assert check("feat: ok\n\nbody can be anything at all") == []


def test_main_exit_codes(capsys):
    assert main(["feat: ok"]) == 0
    assert main(["nope"]) == 1
    assert "error" in capsys.readouterr().out
