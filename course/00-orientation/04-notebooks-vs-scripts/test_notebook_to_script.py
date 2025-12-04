import json
import subprocess
import sys
from pathlib import Path

from notebook_to_script import convert_file, notebook_to_script

HERE = Path(__file__).parent


def test_markdown_becomes_comments_and_magics_are_skipped():
    nb = {"cells": [
        {"cell_type": "markdown", "source": ["# Title"]},
        {"cell_type": "code", "source": ["%timeit 1", "x = 1"]},
    ]}
    script = notebook_to_script(nb)
    assert "# # Title" in script
    assert "# (skipped magic) %timeit 1" in script
    assert "x = 1" in script


def test_string_source_supported():
    assert "y = 2" in notebook_to_script({"cells": [{"cell_type": "code", "source": "y = 2"}]})


def test_demo_notebook_converts_to_runnable_python():
    script = convert_file(HERE / "demo.ipynb")
    ns: dict = {}
    exec(compile(script, "demo", "exec"), ns)
    assert ns["counts"] == {"to": 2, "be": 2, "or": 1, "not": 1}


def test_demo_notebook_is_valid_json():
    assert json.loads((HERE / "demo.ipynb").read_text())["nbformat"] == 4


def test_cli_prints_script():
    out = subprocess.run([sys.executable, str(HERE / "notebook_to_script.py"), str(HERE / "demo.ipynb")], capture_output=True, text=True, check=True)
    assert "counts" in out.stdout
