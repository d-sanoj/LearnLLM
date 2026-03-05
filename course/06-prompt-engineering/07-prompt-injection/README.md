# Prompt injection and defences

Module 06 · Prompt Engineering · lesson 7 of 8

**Goal.** Direct vs indirect injection, delimiting untrusted text, filters and their limits.

## When the input contains instructions

**Prompt injection** is text in a model's input that tries to override its instructions. Simon Willison named it in September 2022, after Riley Goodside showed "ignore previous instructions" attacks. **Indirect prompt injection** (Greshake et al., February 2023) is worse: the malicious instructions arrive inside content the application fetched (a web page, an email, a retrieved document), not from the user at all.

Models cannot reliably tell instructions from data, because both are just tokens. That makes injection a *design* problem, not a filtering problem.

## Defences, from weakest to strongest

1. **Keyword filters** for phrases like "ignore previous instructions". Easy to bypass with paraphrase, misspelling or another language. Useful only as a signal.
2. **Delimit untrusted content** with unambiguous markers, and tell the model that text inside them is data. Helps, does not guarantee.
3. **Least privilege**: the model can only call tools the *current user* is allowed to use; no secrets in prompts.
4. **Human confirmation** for consequential actions (sending email, payments, deletions).
5. **Architecture**: keep untrusted content away from components that can take actions; check outputs before acting.

Module 22 returns to this with defence in depth.

## Code

`injection.py` wraps untrusted text in delimiters containing a random boundary token (so the content cannot fake the closing tag), builds a prompt that labels it as data, and offers a heuristic `injection_signals()` detector. The tests deliberately include an attack that the heuristic **misses**, to make the limitation concrete.

## Exercises

1. Write three paraphrases of an injection and see which the detector catches.
2. Add a check that the model's output does not contain the boundary token.

## Run it

```bash
cd course/06-prompt-engineering
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-prompt-injection
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Term coined Sep 2022, indirect injection (Feb 2023)
