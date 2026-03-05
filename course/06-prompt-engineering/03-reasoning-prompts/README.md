# Reasoning prompts

Module 06 · Prompt Engineering · lesson 3 of 8

**Goal.** Chain-of-thought and self-consistency voting over recorded sample answers.

## Asking models to show their work

**Chain-of-thought (CoT) prompting** (Wei et al., January 2022) showed that asking a model to write intermediate reasoning steps before the answer improves accuracy on multi-step problems. *Large Language Models are Zero-Shot Reasoners* (Kojima et al., May 2022) found that simply adding "Let's think step by step" helps.

**Self-consistency** (Wang et al., March 2022) samples several reasoning paths at a non-zero temperature and takes a **majority vote** over the final answers. Different paths make different mistakes; the right answer tends to recur.

## Engineering the output

Free-form reasoning is hard to parse, so ask for a fixed final line, such as `Answer: <value>`, and extract it with a strict parser. Treat a missing answer line as a failure, not as an empty answer.

## A note on current models

Since late 2024, providers have shipped dedicated *reasoning models* that think internally before answering, and their guidance often says explicit "think step by step" instructions are unnecessary or counter-productive. The durable lessons are: measure on your own task, give the model room for multi-step problems, and parse a strict final answer. Self-consistency remains a useful, model-agnostic way to trade cost for reliability.

## Code

`reasoning.py` builds a CoT prompt with a required answer line, extracts the final answer, and implements `self_consistency()` over a list of sampled completions with an agreement ratio, so callers can escalate when samples disagree. Tests use recorded sample completions, so they run offline and deterministically.

## Exercises

1. Add a threshold: return `None` when agreement is below 60%.
2. Normalise numeric answers ("1,000", "1000.0") before voting.

## Run it

```bash
cd course/06-prompt-engineering
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-reasoning-prompts
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Chain-of-thought (Jan 2022), self-consistency (Mar 2022)
- Care: Dedicated reasoning models change guidance: keep claims general.
