# Agent memory

Module 11 · Agents & Tool Calling · lesson 6 of 12

**Goal.** Conversation buffer, summarisation and long-term memory in a vector store.

## What should an agent remember?

Three kinds of memory, mirroring how assistants are built in practice:

| Memory | Lifetime | Implementation |
|---|---|---|
| **Working memory** | One task | The message list (lesson 3) |
| **Short-term / conversation** | One session | A buffer of recent turns, with older turns **summarised** to fit the context window |
| **Long-term** | Across sessions | Facts and episodes stored in a vector store and **retrieved** by relevance (and recency) when needed |

The "Generative Agents" paper (Park et al., April 2023) scored memories by **relevance, recency and importance**, an approach many memory layers now copy.

Design rules:

- Decide explicitly what is written to long-term memory (user preferences, decisions), and let users see and delete it.
- Summaries lose detail; keep the original transcript for audit.
- Retrieved memories go into the prompt as *data*, clearly labelled, like RAG context.

## Code

`memory.py` implements a token-bounded `ConversationBuffer` that folds evicted turns into a running summary (via a pluggable summariser; the fake concatenates key phrases), and a `LongTermMemory` that scores entries by cosine similarity and exponential recency decay. Tests check eviction and summarisation, retrieval ranking, recency effects and deletion.

## Exercises

1. Add an importance score supplied when a memory is written and include it in ranking.
2. Persist long-term memory to Chroma (module 09).

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-agent-memory
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Generative Agents (Apr 2023)
