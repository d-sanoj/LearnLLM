# Provider abstraction

Module 07 · Calling LLM APIs · lesson 8 of 9

**Goal.** One LLMClient port with OpenAI-compatible, Anthropic-style, local and fake adapters.

## One interface, many providers

Teams rarely stay on one model provider: prices change, new models appear, some data must stay on-premises, and an outage at one provider should not stop the product. Hard-wiring one SDK throughout the code makes switching expensive. Apply the **ports and adapters** pattern from module 04:

- A **port**: `LLMClient.complete(messages, **options) -> Completion`, owned by your application.
- **Adapters** per provider family, translating to their wire format:
  - **OpenAI-compatible** (`/v1/chat/completions`): OpenAI, Azure OpenAI, vLLM, Ollama's compatibility endpoint (Ollama itself appeared in 2023), many gateways.
  - **Anthropic Messages API** (`/v1/messages`, generally available from 2024): system prompt as a separate field, `max_tokens` required, `x-api-key` and `anthropic-version` headers, response content as a list of blocks.
  - **Fake**: deterministic, for tests.
- A **factory** that chooses the adapter and model from configuration.

Libraries such as LiteLLM and LangChain provide this abstraction for many providers; writing a small one yourself shows exactly what they do and keeps your core independent of them.

## Code

`llm_client.py` defines the port, a `Completion` result and the factory. `adapters.py` implements the three adapters with httpx. Tests use **respx** to stand in for both HTTP APIs and assert the exact request each adapter sends (headers, URL, body shape) and how the response is normalised.

Model names and URLs come from configuration, never from code, because they change often.

## Exercises

1. Add a `FallbackClient` that tries a second adapter when the first raises.
2. Add streaming to the port and implement it for the fake adapter.

## Run it

```bash
cd course/07-llm-apis
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-provider-abstraction
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Anthropic Messages API (2024), Ollama (2023)
- Care: Vendor SDKs and model names change often: models come from config.

## See also

Compare with your Day 3 notebook on other clients, LangChain and LiteLLM (`Notebooks/day3.ipynb`).
