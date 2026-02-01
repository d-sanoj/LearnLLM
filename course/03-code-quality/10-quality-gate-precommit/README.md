# Pre-commit hooks and the quality gate

Module 03 · Code Quality & Enterprise Project Structure · lesson 10 of 10

**Goal.** One command runs ruff, mypy and pytest; pre-commit enforces it before every commit.

## One command, every time

Quality checks only help if they always run. The **quality gate** is a single command that runs formatting checks, lint, type checks and tests in order, failing on the first problem. Developers run it locally; CI runs the same command, so "works on my machine" and "passes in CI" mean the same thing.
