# Model Context Protocol concepts

Module 11 · Agents & Tool Calling · lesson 9 of 12

**Goal.** Hosts, clients and servers; tools, resources, prompts; JSON-RPC messages; the NxM integration problem.

## One protocol instead of N×M integrations

Every AI application (chat clients, IDEs, agents) wants access to every data source and tool (files, tickets, databases, SaaS APIs). Without a standard, that is N applications × M integrations of custom glue. The **Model Context Protocol** (MCP), announced by Anthropic as an open standard on 25 November 2024, turns it into N + M: each application implements an MCP *client* once, each system exposes an MCP *server* once.

Roles:

- **Host**: the application the user interacts with (a chat app, an IDE). It manages one **client** per server connection and decides what the model sees.
- **Server**: a program exposing capabilities over the protocol, locally over **stdio** or remotely over **Streamable HTTP**.

Server primitives:

| Primitive | Controlled by | Example |
|---|---|---|
| **Tools** | The model (with host approval) | `create_ticket(title, priority)` |
| **Resources** | The application | `tickets://open` as readable context |
| **Prompts** | The user | A "triage this ticket" template |

Messages are **JSON-RPC 2.0**: requests with `id`, `method`, `params`; responses with `result` or `error`; notifications without `id`. A session starts with `initialize` (protocol version and capability negotiation), then `notifications/initialized`, then calls such as `tools/list` and `tools/call`.

Security is the host's job as much as the server's: servers are code you run, tool descriptions are untrusted input to the model, and side-effecting tools still need human approval (lesson 4).

## Code

`mcp_concepts.md` summarises the architecture. `message_examples.json` holds a realistic initialize → list → call exchange (protocol version `2025-11-25`, the current one when this lesson was written). The tests validate every message against JSON-RPC 2.0 rules and check that responses match request IDs and that the tool call uses a listed tool with schema-valid arguments.

## Exercises

1. Add a `resources/read` request and response to the examples.
2. Write the error response for calling an unknown tool.

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-mcp-concepts
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- MCP announced (Nov 25 2024)
- Care: MCP announced Nov 25 2024 (verified); the Python SDK is still evolving quickly, so this module pins the 1.x line.
