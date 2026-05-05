# Planning and decomposition

Module 11 · Agents & Tool Calling · lesson 5 of 12

**Goal.** Plan-and-execute with step validation and replanning on failure.

## Plan first, then act

A pure ReAct loop decides one step at a time and can wander. **Plan-and-execute** separates the two (Plan-and-Solve prompting, Wang et al., May 2023, and the LangChain "plan-and-execute" agents that followed):

1. A **planner** call turns the goal into an ordered list of steps, each naming a tool and expected output.
2. The plan is **validated** in code: known tools only, step count within limits, dependencies refer to earlier steps.
3. An **executor** runs steps in order, passing earlier results forward.
4. On failure, the **replanner** gets the goal, completed steps and the error, and returns a revised remainder of the plan. A replan budget prevents infinite loops.

Benefits: fewer LLM calls than step-by-step reasoning, a plan a human can review before execution, and clear points for checkpoints. Cost: plans go stale when early results surprise you, hence replanning.

## Code

`planner.py` defines `PlanStep` and `Plan` (Pydantic), `validate_plan`, an `Executor` with `{step_n}` references to earlier outputs, and a `run` function that replans on failure with a fake planner. Tests cover validation errors, reference resolution, a successful replan and the replan budget.

## Exercises

1. Let independent steps run in parallel (build a dependency graph).
2. Ask for human approval of the plan before execution.

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-planning-decomposition
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Plan-and-Solve prompting (May 2023)
