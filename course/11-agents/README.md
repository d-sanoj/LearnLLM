# 11 · Agents & Tool Calling

Agent loops, tools, memory and protocols, built without heavy frameworks first.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-05-04T14:10:53Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [What is an agent?](01-what-is-an-agent/) | ReAct (Oct 2022), Building effective agents (Dec 19 2024) |
| 02 | [Tool schemas and registry](02-tool-schemas-registry/) | JSON Schema 2020-12 (Dec 2020) |
| 03 | [The agent loop from scratch](03-agent-loop/) | ReAct (Oct 2022) |
| 04 | [Safe tool execution](04-safe-tool-execution/) | OWASP LLM Top 10 v1.0 (Aug 2023) |
| 05 | [Planning and decomposition](05-planning-decomposition/) | Plan-and-Solve prompting (May 2023) |
| 06 | [Agent memory](06-agent-memory/) | Generative Agents (Apr 2023) |
| 07 | [Reflection and guardrails](07-reflection-guardrails/) | Reflexion (Mar 2023) |
| 08 | [Workflow patterns](08-workflow-patterns/) | Building effective agents (Dec 19 2024) |
| 09 | [Model Context Protocol concepts](09-mcp-concepts/) | MCP announced (Nov 25 2024) |
| 10 | [Build an MCP server](10-mcp-server/) | MCP Python SDK (Nov 2024) |
| 11 | [State machines and graph orchestration](11-graph-orchestration/) | LangGraph (Jan 2024) |
| 12 | [Mini project: IT helpdesk agent](12-helpdesk-agent/) | Combines the lessons above |
