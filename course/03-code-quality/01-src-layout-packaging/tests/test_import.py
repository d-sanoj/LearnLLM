import tomllib
from pathlib import Path

import aiservice

ROOT = Path(__file__).resolve().parents[1]


def test_greeting():
    assert aiservice.greeting() == "Hello, world!"
    assert aiservice.greeting("Ada") == "Hello, Ada!"


def test_version_matches_pyproject():
    meta = tomllib.loads((ROOT / "pyproject.toml").read_text())
    assert meta["project"]["version"] == aiservice.__version__


def test_package_lives_under_src():
    assert Path(aiservice.__file__).resolve().is_relative_to(ROOT / "src")


def test_console_script_target_exists():
    meta = tomllib.loads((ROOT / "pyproject.toml").read_text())
    target = meta["project"]["scripts"]["aiservice-hello"]
    module, func = target.split(":")
    assert module == aiservice.__name__ and callable(getattr(aiservice, func))
