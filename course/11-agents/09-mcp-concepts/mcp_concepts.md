# MCP at a glance

```text
+---------------- Host (chat app / IDE / agent) ----------------+
|  model  <->  host logic  <->  client A  <->  client B          |
+-------------------------------|--------------|-----------------+
                                | stdio        | Streamable HTTP
                          server: tickets   server: docs
```

- Lifecycle: `initialize` -> `notifications/initialized` -> operations -> shutdown.
- Capabilities negotiated at initialize: e.g. server `tools`, `resources`, `prompts`; client `sampling`, `roots`, `elicitation`.
- Tools: `tools/list`, `tools/call` (result has `content` blocks and `isError`).
- Resources: `resources/list`, `resources/read`, optional subscriptions.
- Prompts: `prompts/list`, `prompts/get`.
- Transports: stdio for local servers; Streamable HTTP for remote servers (with OAuth-based authorisation).

Trust model: treat tool descriptions and results as untrusted text; require user consent for tool calls and data access.
