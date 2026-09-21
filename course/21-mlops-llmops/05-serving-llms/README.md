# Serving LLMs

Module 21 · Deployment, MLOps & LLMOps · lesson 5 of 10

**Goal.** OpenAI-compatible server around a tiny local model; llama.cpp, vLLM and Ollama compared.

## Running a model behind an API

Most tools and SDKs speak the **OpenAI-compatible** HTTP API (`POST /v1/chat/completions`, `GET /v1/models`), so a self-hosted model that exposes it can be swapped in by changing a base URL.

| Server | Strength | Typical use |
|---|---|---|
| **llama.cpp** (March 2023) | C/C++ inference with quantised GGUF models; CPU and Apple Silicon friendly; ships `llama-server` with an OpenAI-compatible API | Laptops, edge, small CPU deployments |
| **Ollama** (2023) | Friendly wrapper around llama.cpp: model library, `ollama run`, local API | Developer machines, quick prototypes |
| **vLLM** (2023; PagedAttention paper September 2023) | High-throughput GPU serving with continuous batching and prefix caching; OpenAI-compatible server | Production GPU serving |
| Hugging Face TGI and others | Similar GPU serving niche | Production GPU serving |

None of these run as part of this lesson: they are separate binaries or need GPUs. Instead you build a minimal OpenAI-compatible server in FastAPI around a **tiny local model** (SmolLM2-135M-Instruct through `transformers`) to see exactly what such servers do: apply the chat template, generate with the requested `max_tokens`/`temperature`, count tokens and return the standard response shape, optionally as a stream of `chat.completion.chunk` Server-Sent Events.

## Code

`serve_llm.py` defines a `Backend` protocol, a deterministic `EchoBackend` for tests, a `HFBackend` that runs SmolLM2-135M-Instruct on CPU, and the FastAPI app with `/v1/models` and `/v1/chat/completions` (streaming and non-streaming). Tests check the response schema, usage counting, streaming chunks ending with `data: [DONE]`, validation errors, and run the real model only if it is in the local Hugging Face cache.

## Exercises

1. Point the OpenAI Python SDK at your server with `base_url="http://localhost:8000/v1"` and call it.
2. If you have Ollama installed, compare its `/v1/chat/completions` response with yours field by field.

## Run it

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-serving-llms
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- llama.cpp (Mar 2023), vLLM (2023), Ollama (2023)
