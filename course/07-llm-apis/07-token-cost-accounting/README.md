# Token and cost accounting

Module 07 · Calling LLM APIs · lesson 7 of 9

**Goal.** Usage objects, price tables as config, budget guard that stops runaway spend.

## Every call has a price

LLM APIs bill per **token**, usually with different prices for input (prompt) and output (completion) tokens, quoted per million tokens. A chatty prompt template multiplied by a million requests is real money, and a bug that loops calls can burn a monthly budget in an afternoon.

## Practices

- **Read usage from responses** (`usage.prompt_tokens`, `usage.completion_tokens`) rather than estimating after the fact. Estimate *before* a call with a tokenizer (tiktoken, released December 2022) to check context limits and budgets.
- Keep **prices in configuration**, not code. Prices change; models are renamed. The price table here uses invented model names and prices on purpose: look up your provider's current price page.
- **Attribute cost** to a feature, team or tenant with tags, so you know what is expensive.
- Put a **budget guard** in the call path that refuses calls once a limit is reached, and alert well before that.
- Cheaper levers: shorter prompts, smaller models for easy tasks (routing), caching (next lessons), lower `max_tokens`.

## Code

`prices.json` is an example price table. `cost.py` provides `estimate_tokens()` with tiktoken's `o200k_base` encoding, a `Usage` record, `cost_of(usage, prices)`, and a `BudgetGuard` that records spend per tag and raises `BudgetExceeded` *before* a call that would exceed the limit, using an estimate of the maximum possible cost. Tests use exact decimal arithmetic.

## Exercises

1. Add a monthly reset to `BudgetGuard`.
2. Report the top three tags by spend.

## Run it

```bash
cd course/07-llm-apis
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-token-cost-accounting
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- tiktoken (Dec 2022)
