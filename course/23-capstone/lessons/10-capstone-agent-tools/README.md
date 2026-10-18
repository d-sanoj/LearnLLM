# Agent tools for ticketing

Module 23 · Capstone: AI Support Platform · lesson 10 of 22

**Goal.** Agent that searches knowledge and files tickets with approval gates.

## An assistant that can act, within limits

The agent (module 11) answers questions *and* takes actions through **tools** (FR-4):

| Tool | Scope needed | Approval |
|---|---|---|
| `search_knowledge(query)` | `ask` | no |
| `ticket_status(ticket_id)` | `tickets:read:own` (own tickets) or `tickets:read` | no |
| `create_ticket(subject, body, category, priority)` | `tickets:create` | **yes** |

Safety is designed in, following module 22:

- **Least privilege:** a tool runs only if the caller's token has its scope; the model cannot grant itself permissions.
- **Argument validation:** arguments are checked against each tool's JSON schema before execution.
- **Human approval:** actions with side effects return a *pending approval* with an `approval_id` (a hash of the exact tool and arguments). The client shows the action to the user and calls again with `approve=<id>`. A different action cannot reuse the approval.
- **Step limit and audit:** at most `max_steps` tool calls per request; every call and result is recorded in the response and an audit list.

The **planner** decides the next step from the transcript. The Planner protocol fits an LLM with tool calling (module 07); the default `RuleBasedPlanner` is deterministic so tests and the offline demo behave predictably. `api/agent.py` exposes `POST /agent/chat` and `GET /tickets`.

## Exercises

1. Implement an `LLMPlanner` that asks the gateway for a JSON tool call and validates it with Pydantic.
2. Add an `add_comment(ticket_id, text)` tool that requires approval only when the ticket is not the user's own.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Tool calling, MCP (2024)
