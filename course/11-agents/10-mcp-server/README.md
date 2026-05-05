# Build an MCP server

Module 11 · Agents & Tool Calling · lesson 10 of 12

**Goal.** Expose ticket tools via the Python MCP SDK; test with an in-memory client.

## Exposing tools over MCP

The official Python SDK (`mcp`) includes **FastMCP**, a decorator API that turns typed Python functions into MCP tools, resources and prompts. Type hints and docstrings become the tool's JSON Schema and description.

```python
mcp = FastMCP("tickets")

@mcp.tool()
def create_ticket(title: str, priority: Priority = "normal") -> Ticket: ...

@mcp.resource("tickets://open")
def open_tickets() -> str: ...
```

`mcp.run()` serves over stdio, so hosts such as desktop chat apps and IDEs can launch it as a subprocess; `streamable_http_app()` serves it over HTTP.

**Testing without processes.** The SDK can connect a client and a server through in-memory streams (`create_connected_server_and_client_session`), so tests exercise the real protocol (initialize, list, call) in milliseconds.

**Version note.** This lesson pins `mcp` 1.x as available on its commit date (the lock file records the exact version). Check the SDK changelog before upgrading across a major version.

## Code

`ticket_mcp_server.py` exposes `create_ticket`, `list_tickets` and `close_ticket` tools, an `tickets://open` resource and a `triage` prompt over an in-memory store. Tests use AnyIO's pytest plugin (installed with the SDK) and an in-memory client session to list tools, check generated schemas, call tools, handle an error and read the resource.

## Exercises

1. Run the server over stdio and connect to it from an MCP-capable host.
2. Add a `search_tickets` tool with pagination.

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 10-mcp-server
python ticket_mcp_server.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- MCP Python SDK (Nov 2024)
- Care: Pinned mcp 1.x for this date; an in-memory server smoke test passes.
