# Release v1.0 and demo

Module 23 · Capstone: AI Support Platform · lesson 21 of 22

**Goal.** Tag v1.0.0, generate release notes and rehearse the end-to-end demo script.

## Shipping v1.0.0

A release is a decision, recorded in files and a tag:

- **Semantic Versioning 2.0.0** (2013): `MAJOR.MINOR.PATCH`. 1.0.0 declares the public API (the HTTP endpoints and their schemas) stable; breaking changes now need a major version.
- **`CHANGELOG.md`** follows the *Keep a Changelog* format: an `Unreleased` section collects changes as they merge, and releasing moves them under a dated version heading.
- **`scripts/release.py`** checks that the version is consistent across `pyproject.toml`, `support_platform.__version__` and the newest changelog entry, computes the next version for a bump, and extracts **release notes** for a version from the changelog. Its `check` function runs in CI through `tests/test_release.py`, so an inconsistent release cannot merge.

Release steps for v1.0.0 (run by a maintainer, not by CI):

```bash
python scripts/release.py check
git tag -a v1.0.0 -m "AI Support Platform 1.0.0"
git push origin v1.0.0
python scripts/release.py notes 1.0.0 > notes.md   # paste into the GitHub release
```

`docs/demo_script.md` is the rehearsed end-to-end demo: sign in, ask answerable and unanswerable questions, open a ticket through the agent with approval, view it as an agent, show metrics and the evaluation gate. Rehearsing it found two rough edges, fixed before tagging (see the changelog).

## Exercises

1. Add a `bump` command that edits all three version locations and opens a new `Unreleased` section.
2. Generate the changelog's `Unreleased` section from merged pull request titles.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- SemVer 2.0.0 (2013)
