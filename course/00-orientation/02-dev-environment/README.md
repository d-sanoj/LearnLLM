# Python 3.12 + uv environment

Module 00 · Orientation & Dev Environment · lesson 2 of 5

**Goal.** Create a venv with uv, pin deps, and a script that reports interpreter, OS and package versions.

## Why the environment is part of the design

"Works on my machine" is the most common source of unreproducible AI results: a different `numpy`, a different tokenizer, a different SDK major version and the numbers change. The fix is not a heroic README; it is **declaring the environment as data** and checking it by script.

## The tools

- **Python 3.12** is the interpreter for this course. The repository root pins it in `.python-version` once that file exists; each module also says so in its README.
- **uv** creates virtual environments and installs packages quickly (`uv venv`, `uv pip install`). It first appeared in February 2024, so it is recent: always run `uv --version` and note it.
- **`requirements.in`** lists the packages a module imports directly. **`requirements.txt`** is the *lock*: every direct and transitive package with an exact version, produced with `uv pip compile`.

The lock for each module is compiled with `--exclude-newer <timestamp>`, which refuses any release published after that moment. Anything you install from the lock therefore existed on the day the lesson was written.

## What `env_check.py` does

It prints the interpreter version, operating system, and the installed version of any packages you name, and exits non-zero if the interpreter is older than the course minimum. Run it at the top of a bug report: it answers the first five questions anyone will ask.

```bash
python env_check.py numpy pytest
```

## Enterprise habit

Teams keep the lock in version control, rebuild environments from it in CI, and treat a changed lock as a reviewed change, exactly like code.

## Exercises

1. Run `python env_check.py pytest` and compare the version with `requirements.txt`.
2. Change `MIN_PYTHON` in the script to `(3, 99)` and confirm the exit code is 1.

## Run it

```bash
cd course/00-orientation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-dev-environment
python env_check.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- uv first release (Feb 2024), Python 3.12 (Oct 2023)
- Care: uv is new (2024): pin the version released before the day.
