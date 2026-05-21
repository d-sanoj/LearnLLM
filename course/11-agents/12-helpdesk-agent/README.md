# Mini project: IT helpdesk agent

Module 11 · Agents & Tool Calling · lesson 12 of 12

**Goal.** Agent with RAG and ticket tools, step limits and evaluation on scripted scenarios.

## Mini project: an IT helpdesk agent

This project combines the module: an agent that answers IT questions from a knowledge base and manages tickets.

- **Tools** (`helpdesk/tools.py`): `search_kb` (keyword retrieval over a small knowledge base), `create_ticket`, `get_ticket_status`, and `reset_password`, which is side-effecting and requires approval.
- **Agent** (`helpdesk/agent.py`): a tool-calling loop with a step limit, tool errors as observations, an allow-list, an approval gate and a full trace.
- **Evaluation**: scripted scenarios, each with a scripted LLM, an expected final answer fragment and expected tool usage. The suite reports task success rate and average steps, the same shape of evaluation module 12 automates.

The scripted LLM keeps tests deterministic; plugging a real model in means implementing the `LLM` protocol with the provider abstraction from module 07.

## Code

Tests run four scenarios: a knowledge-base answer, ticket creation, a password reset that is refused without approval and succeeds with it, and a runaway script that hits the step limit. They also check the evaluation summary.

## Exercises

1. Write a fifth scenario where the KB has no answer and the agent should open a ticket.
2. Implement the `LLM` protocol with a real model and run the scenarios against it (expect lower success than the scripted runs).

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 12-helpdesk-agent
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Combines the lessons above
