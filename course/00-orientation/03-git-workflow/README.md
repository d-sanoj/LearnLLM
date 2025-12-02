# Git workflow for a learning repo

Module 00 · Orientation & Dev Environment · lesson 3 of 5

**Goal.** Branching, atomic commits, Conventional Commits; a small commit-message linter with tests.

## Why a learning repo still needs a workflow

A repository is a lab notebook that other people (and future you) can read. Small, well-named commits make that readable; huge "update" commits do not.

## Practices

- **Atomic commits.** One logical change per commit: a lesson's text, its code, its tests. If you cannot describe the commit in one line, split it.
- **Branches for risky work.** `main` stays runnable. Experiments live on short-lived branches.
- **Conventional Commits.** A tiny grammar for messages: `type(scope): summary`, where `type` is one of `feat`, `fix`, `docs`, `test`, `refactor`, `chore`. It makes history searchable and lets tools generate changelogs later.
- **Ignore what should not be tracked.** Virtual environments, caches and secrets never go in Git. A `.gitattributes` file keeps line endings and diff behaviour consistent across machines.

## The commit-message checker

`commit_msg_check.py` validates the first line of a message against the Conventional Commits shape: a known type, an optional scope in parentheses, an optional `!` for breaking changes, a colon, a space and a non-empty summary of at most 72 characters. It is the kind of check a `commit-msg` hook or CI job runs.

```bash
python commit_msg_check.py "feat(rag): add BM25 retriever"
```

## Exercises

1. Make the checker accept the type `perf` and add a test.
2. Write three commit messages for a change that adds a feature and its tests; run them through the checker.

## Run it

```bash
cd course/00-orientation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-git-workflow
python commit_msg_check.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Git (2005), Conventional Commits 1.0 (2019)
