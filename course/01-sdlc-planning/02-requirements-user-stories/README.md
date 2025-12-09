# Requirements and user stories

Module 01 · SDLC & Planning Fundamentals · lesson 2 of 6

**Goal.** Write INVEST user stories with Gherkin acceptance criteria; validator flags vague stories.

## From wishes to testable statements

A **user story** is a short sentence that captures who wants what and why: *As a support agent, I want tickets auto-labelled so that I can triage faster.* It is a reminder to have a conversation, not a specification.

Good stories are **INVEST** (Bill Wake, 2003): Independent, Negotiable, Valuable, Estimable, Small, Testable. The last one matters most for engineers: if you cannot say how you would check the story, it is not ready.

## Acceptance criteria with Gherkin

Gherkin (from the Cucumber tool, 2008) writes criteria as **Given / When / Then** scenarios:

```text
Given a ticket mentioning "password reset"
When the triage service classifies it
Then the category is "account-access"
```

Each scenario maps almost one-to-one onto an automated test.

## Code

`user_story.py` parses the standard template ("As a ... I want ... so that ...") into a dataclass and runs two checks: it flags **vague words** ("fast", "easy", "better", "etc.") that cannot be tested, and it requires at least one complete Given/When/Then scenario. `example_requirements.md` shows a short set of stories for the course's Ticket Triage service.

## Enterprise habit

A "definition of ready" lists what a story needs before work begins: a clear value, acceptance criteria, and a size small enough to finish in one iteration.

## Exercises

1. Add "robust" and "user-friendly" to the vague list; add a test.
2. Write two stories for an AI feature and run them through `check_story`.

## Run it

```bash
cd course/01-sdlc-planning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-requirements-user-stories
python user_story.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- User stories (XP, 1999), INVEST (2003), Gherkin/Cucumber (2008)
