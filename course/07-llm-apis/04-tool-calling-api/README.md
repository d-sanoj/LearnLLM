# Tool and function calling

Module 07 · Calling LLM APIs · lesson 4 of 9

**Goal.** Tool schemas, parsing tool calls, executing and returning results through a fake model.

## Letting the model ask your code for help

**Function calling** (OpenAI, 13 June 2023; now called *tool calling*, and offered by every major provider) lets a model request that *your code* run a function. You describe tools with a name, a description and a JSON Schema for the arguments. The model replies either with text or with one or more `tool_calls`; your code executes them and sends the results back as `tool` messages; the model then writes the final answer.

```text
user: What's the status of ticket 42?
assistant: tool_calls=[get_ticket_status({"ticket_id": 42})]
tool (call_1): {"status": "open", "assignee": "sam"}
assistant: Ticket 42 is open and assigned to Sam.
```

The model never executes anything. **You** decide which functions exist, validate arguments, enforce permissions, and limit the number of rounds.

## Code

`tool_calling.py` defines a `get_ticket_status` tool (schema plus implementation), a registry mapping names to functions, and `run_with_tools()`: call the model with the tool list; if it returns tool calls, parse and validate the arguments, execute, append the results with the matching `tool_call_id`, and call again; stop at a final answer or after `max_rounds`. Unknown tools and invalid arguments become error results sent back to the model rather than crashes. Tests use the fake server, which requests the first tool once and then answers from the tool result.

Module 11 builds full agents on this loop.

## Exercises

1. Add a second tool `search_kb(query)` and make the registry choose by name.
2. Add an allow-list so a user role can only use some tools.

## Run it

```bash
cd course/07-llm-apis
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-tool-calling-api
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Function calling (Jun 13 2023)
