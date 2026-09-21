# The ML and LLM lifecycle

Module 21 · Deployment, MLOps & LLMOps · lesson 1 of 10

**Goal.** Lifecycle stages, technical debt and maturity levels; checklist tool.

## Models are only a small part of the system

*Hidden Technical Debt in Machine Learning Systems* (Sculley et al., NeurIPS, December 2015) showed that the model code is a small box surrounded by data collection, feature extraction, configuration, serving, monitoring and process management, and that ML adds its own kinds of debt: entanglement ("changing anything changes everything"), undeclared consumers of model outputs, data dependencies, feedback loops and configuration sprawl.

**The lifecycle**, for classic ML and for LLM applications:

| Stage | Classic ML | LLM application |
|---|---|---|
| Data | Collect, label, version datasets | Collect documents, eval sets, feedback |
| Develop | Train, tune, track experiments | Prompt and retrieval design, fine-tuning, track prompt versions |
| Evaluate | Offline metrics on held-out data | Eval sets, LLM-as-judge, safety tests (module 12) |
| Package | Model artifact + environment | Prompt + model id + retrieval config as one versioned unit |
| Deploy | Serve behind an API, roll out gradually | Same, plus provider routing and budgets |
| Monitor | Drift, accuracy, latency | Quality sampling, cost, latency, safety incidents |
| Improve | Retrain on new data | Update prompts, documents, fine-tunes from feedback |

**Maturity levels** (in the spirit of Google's MLOps levels 0–2): level 0 is manual notebooks and hand-deployed artifacts; level 1 automates the training/evaluation pipeline and tracks everything; level 2 adds CI/CD for the pipeline itself, automated deployment with gates and monitoring-triggered retraining or re-evaluation.

**LLMOps** is the same discipline where the "model" often lives at a provider: the things you version and release are prompts, retrieval configuration, tool definitions and model choices.

## Code

`lifecycle.py` contains a checklist of practices per stage with the maturity level each belongs to, a scorer that reports the team's maturity (the highest level whose practices are all in place) and the next practices to adopt, and a debt detector for common smells in a project description (unversioned prompts, no eval gate, undeclared consumers). Tests cover scoring and detection.

## Exercises

1. Score the capstone project's plan from module 20 and list the three next practices.
2. Add a feedback-loop smell: model outputs used as future training labels without review.

## Run it

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-mlops-lifecycle
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Hidden Technical Debt in ML Systems (Dec 2015)
