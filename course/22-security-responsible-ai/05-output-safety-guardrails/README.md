# Output safety and guardrails

Module 22 · Security & Responsible AI · lesson 5 of 8

**Goal.** Schema checks, moderation hooks and refusals with a policy test set.

## Checking what goes out

Input defences reduce attacks; **output guardrails** decide whether a response may be shown or acted on. Layers, from cheap to expensive:

1. **Structural checks:** the response parses against its schema (module 06), required fields are present, lengths and enums are valid.
2. **Policy checks:** rules for the domain: no promises of refunds above policy, no legal or medical advice, no other customers' data, no internal URLs.
3. **Moderation:** classify text for harmful categories. Hosted moderation endpoints (for example OpenAI's, launched in 2022) and open models such as **Llama Guard** (December 2023) do this; here a keyword classifier stands in behind the same interface.
4. **Groundedness:** for answers, claims should be supported by retrieved sources (module 12).

On failure, choose deliberately: **block** with a safe refusal, **repair** (retry with feedback, module 06), or **escalate** to a human. Refusals should be helpful: say what you can do instead.

Maintain a **policy test set**: labelled examples of allowed and disallowed outputs. Run it in CI like any other test suite and track over-blocking as well as under-blocking.

## Code

`guardrails.py` defines a reply schema with Pydantic, policy rules, a pluggable moderation function, and a guard that returns *allow*, *block* (with a refusal message) or *escalate* plus reasons. A FastAPI endpoint wraps a reply generator with the guard. Tests run the policy test set and the endpoint.

## Exercises

1. Add a "repair" decision that retries the generator once with the guard's reasons as feedback.
2. Swap the keyword moderation for a hosted moderation API behind the same function signature.

## Run it

```bash
cd course/22-security-responsible-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-output-safety-guardrails
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Moderation APIs (2022-23)
