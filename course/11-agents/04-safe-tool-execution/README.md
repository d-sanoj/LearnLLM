# Safe tool execution

Module 11 · Agents & Tool Calling · lesson 4 of 12

**Goal.** Allow-lists, argument validation, timeouts, least privilege and human approval gates.

## Tools are where agents touch the world

A model that can call `delete_user` will, eventually, call it wrongly: a confused plan, a prompt injection in retrieved text, a hallucinated ID. Defence in depth:

| Control | What it prevents |
|---|---|
| **Allow-list** per agent and per user role | Calling tools that were never meant for this context |
| **Argument validation** (schema + business rules) | Malformed or out-of-range inputs, path traversal |
| **Least privilege** credentials per tool | Blast radius when something goes wrong |
| **Timeouts** and resource limits | Hanging or runaway tools |
| **Human approval** for side effects (payments, deletes, emails) | Irreversible mistakes |
| **Audit log** of every call | Undetected misuse |
| **Dry-run** modes | Surprises when testing |

Classify tools as *read-only* or *side-effecting*; side-effecting tools default to requiring approval. Approval must show the exact arguments, and the agent must not be able to approve itself.

## Code

`sandbox.py` provides a `SafeExecutor` wrapping tools with an allow-list, per-tool validators (including a path-traversal check for a file reader confined to a base directory), a thread-based timeout, an `Approver` callback for side-effecting tools and an audit log. Tests cover each control.

## Exercises

1. Add a rate limit (maximum calls per tool per run).
2. Run untrusted code tools in a subprocess with a CPU-time limit instead of a thread.

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-safe-tool-execution
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- OWASP LLM Top 10 v1.0 (Aug 2023)
