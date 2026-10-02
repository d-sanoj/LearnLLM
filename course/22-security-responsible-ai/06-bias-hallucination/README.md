# Bias and hallucination evaluation

Module 22 · Security & Responsible AI · lesson 6 of 8

**Goal.** Group metrics and hallucination checks on a synthetic dataset.

## Fair to everyone, true to the sources

**Bias.** *Gender Shades* (Buolamwini and Gebru, February 2018) showed commercial face-analysis systems were far less accurate for darker-skinned women: aggregate accuracy hid large **group disparities**. The lesson generalises: always break metrics down by relevant groups (language, region, customer tier, dialect).

Common group metrics for a classifier making a decision (for example, "escalate to priority support"):

- **Demographic parity difference:** gap in positive-decision rates between groups.
- **Disparate impact ratio:** lowest group rate / highest group rate. The US "four-fifths rule" (EEOC guidelines, 1978) treats a ratio below 0.8 as a signal of adverse impact in hiring.
- **Equal opportunity difference** (Hardt et al., 2016): gap in true-positive rates, that is, among tickets that *should* be escalated, how often each group is.

Metrics can conflict; choose with stakeholders based on the harm you want to prevent, and report uncertainty with small groups.

**Hallucination.** *TruthfulQA* (September 2021) measured how often models repeat common falsehoods. In applications, the most actionable checks are **groundedness** against your own sources (module 12) and **consistency**: sample several answers and flag claims they disagree on (the idea behind SelfCheckGPT, 2023).

## Code

`fairness.py` computes selection rates, demographic parity difference, disparate impact and equal opportunity difference with bootstrap confidence intervals, on a synthetic ticket-escalation dataset with a built-in bias by language. It also implements a claim-level groundedness check and a sampling-consistency check. Tests verify the metrics on hand-computed examples and detect the injected bias.

## Exercises

1. Mitigate the bias with per-group thresholds and report the effect on each metric and on overall accuracy.
2. Add an intersectional breakdown (language × tier) and discuss sample sizes.

## Run it

```bash
cd course/22-security-responsible-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-bias-hallucination
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Gender Shades (Feb 2018), TruthfulQA (Sep 2021)
