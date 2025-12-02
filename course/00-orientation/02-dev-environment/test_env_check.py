import sys

import env_check


def test_python_ok_accepts_current_and_rejects_future():
    assert env_check.python_ok()
    assert not env_check.python_ok(minimum=(99, 0))
    assert env_check.python_ok((3, 12), (3, 11))


def test_package_version_known_and_missing():
    assert env_check.package_version("pytest")
    assert env_check.package_version("definitely-not-a-package-xyz") is None


def test_report_contains_requested_packages():
    info = env_check.report(["pytest", "definitely-not-a-package-xyz"])
    assert info["pytest"] is not None
    assert info["definitely-not-a-package-xyz"] is None
    assert info["python"].startswith(str(sys.version_info.major))


def test_main_exit_code_ok(capsys):
    assert env_check.main(["pytest"]) == 0
    assert "pytest" in capsys.readouterr().out
