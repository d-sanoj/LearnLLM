# Anatomy of a prompt

Module 06 · Prompt Engineering · lesson 1 of 8

**Goal.** System, user, assistant roles and message lists; build and validate chat payloads.

## What a chat request is made of

Chat models are called with a **list of messages**, each with a role. OpenAI introduced this shape with the Chat Completions API on 1 March 2023 (alongside `gpt-3.5-turbo`), and nearly every provider and open-source server now accepts something similar.

- **system**: instructions that frame the whole conversation (persona, rules, output format). Some newer APIs call this the *developer* message; the idea is the same.
- **user**: what the person asked.
- **assistant**: earlier model replies, included so the model remembers the conversation. The model itself is stateless: *you* send the history every time.
- **tool**: results of tool calls (module 07).

## Anatomy of a good system prompt

1. Role and audience: "You are a support assistant for an internal IT help desk."
2. Task and boundaries: what to do, what not to do, when to hand over to a human.
3. Output format: length, structure, JSON schema if needed.
4. Context: policies, facts, retrieved documents (module 10).

Keep instructions specific and testable; "be helpful" adds nothing.

## Code

`messages.py` builds and validates a message list: one optional system message first, user and assistant turns alternating, the last turn from the user, no empty content. `trim_history()` keeps the system message and the most recent turns within a character budget, a simple form of context management. `to_payload()` produces a request body in the common Chat Completions shape.

## Exercises

1. Add support for a `developer` role and decide how validation should treat it.
2. Change `trim_history` to keep the first user message as well as the latest turns.

## Run it

```bash
cd course/06-prompt-engineering
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-prompt-anatomy
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Chat Completions API (Mar 1 2023)
