# What is an agent?

Module 11 · Agents & Tool Calling · lesson 1 of 12

**Goal.** Workflows vs agents, the observe-think-act loop, ReAct explained with a scripted LLM.

## Workflows and agents

Anthropic's "Building effective agents" (19 December 2024) draws a useful line:

- A **workflow** orchestrates LLM calls and tools through **predefined code paths**. You decide the steps; the model fills them in.
- An **agent** lets the model **decide the next step** dynamically, using tools in a loop, until it judges the task done.

Agents trade predictability, cost and latency for flexibility. Start with the simplest thing that works: a single well-prompted call, then a workflow, and only then an agent for open-ended tasks where you cannot hard-code the path.

The agent loop is **observe → think → act**: the model sees the goal and the history, chooses a tool call (or a final answer), the runtime executes the tool and appends the observation, and the loop repeats. **ReAct** (Yao et al., October 2022) made this concrete by interleaving *Thought*, *Action* and *Observation* lines in the prompt; modern APIs express the same idea with native tool calls (module 07).

## Code

`agent_vs_workflow.py` solves the same task ("what is the weather where our next meeting is?") two ways: a fixed workflow (look up meeting, then weather) and a ReAct-style agent driven by a **scripted LLM** that returns predetermined Thought/Action lines. Tests check both reach the same answer, that the agent's transcript has the ReAct structure, and that the agent stops at the step limit when the script never finishes.

## Exercises

1. Add a task the fixed workflow cannot handle (the meeting has no location) and let the agent ask for it.
2. Count LLM calls for each approach; which is cheaper?

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-what-is-an-agent
python agent_vs_workflow.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- ReAct (Oct 2022), Building effective agents (Dec 19 2024)
- Care: Dec 19 2024 article (verified) is referenced.
