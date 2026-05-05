# The agent loop from scratch

Module 11 · Agents & Tool Calling · lesson 3 of 12

**Goal.** Loop with max steps, stop conditions, scratchpad and a scripted fake LLM.

## Writing the loop yourself

Frameworks hide the loop; writing it once makes every framework readable. A minimal tool-calling agent:

```text
messages = [system, user goal]
for step in range(max_steps):
    reply = llm(messages, tools)
    if reply has no tool calls: return reply.text          # final answer
    for call in reply.tool_calls:
        result = registry.execute(call.name, call.arguments)
        messages.append(tool message with result)
raise StepLimitExceeded
```

Production concerns, all in the code:

- **Stop conditions**: final answer, step limit, token or cost budget, repeated identical calls (a loop detector).
- **Scratchpad**: the message list *is* the agent's working memory; keep it inspectable for debugging.
- **Errors as observations**: tool failures go back to the model so it can retry with fixed arguments.
- **Traces**: record every step (LLM output, tool, arguments, result, duration) for evaluation (module 12).

## Code

`agent.py` contains `Agent.run(goal)` using the registry pattern from lesson 2, a `ScriptedLLM` that returns a queue of tool calls and texts, and an `AgentResult` with the answer, steps and stop reason. Tests cover a successful multi-tool run, error recovery, the step limit and the repeated-call detector.

## Exercises

1. Add a token budget stop condition using the cost accounting from module 07.
2. Support parallel tool calls in one reply.

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-agent-loop
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- ReAct (Oct 2022)
