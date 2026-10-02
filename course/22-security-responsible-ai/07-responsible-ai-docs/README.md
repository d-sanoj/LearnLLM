# Responsible AI documentation

Module 22 · Security & Responsible AI · lesson 7 of 8

**Goal.** Model card, datasheet and risk assessment templates for the platform.

## Writing down what the system is and is not for

Documentation is a control: it forces decisions about intended use, limits and risks, and lets others check them.

- **Datasheets for Datasets** (Gebru et al., March 2018): motivation, composition, collection process, preprocessing, uses, distribution and maintenance of a dataset.
- **Model Cards** (Mitchell et al., October 2018): model details, intended use and out-of-scope uses, factors, metrics, evaluation data, ethical considerations and caveats, with results **broken down by group**.
- **NIST AI Risk Management Framework 1.0** (January 2023): four functions, **Govern, Map, Measure, Manage**, a voluntary structure for AI risk work.
- **EU AI Act** (Regulation (EU) 2024/1689), in force since **1 August 2024**, with obligations phased in: prohibited practices from 2 February 2025 and general-purpose AI model obligations from 2 August 2025, with most remaining provisions scheduled from 2 August 2026 onwards. The European Commission proposed changes to parts of this timeline in November 2025, so check the official sources for the dates that currently apply. This lesson states facts, not legal advice.

For the AI Support Platform, `MODEL_CARD.md` documents the triage classifier and `DATASHEET.md` its evaluation data. They live in the repository, are reviewed in pull requests, and are validated in CI so required sections and evidence cannot silently disappear.

## Code

`validate_cards.py` checks that a model card and datasheet contain the required sections, that the model card reports metrics per group, names out-of-scope uses and a contact, and that every metric references an evaluation dataset described in the datasheet. Tests validate the real documents and broken copies.

## Exercises

1. Add a risk register section mapped to the NIST AI RMF functions.
2. Generate the metrics table in the model card from an evaluation run (module 12) instead of typing it.

## Run it

```bash
cd course/22-security-responsible-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-responsible-ai-docs
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Model Cards (Oct 2018), Datasheets (Mar 2018), NIST AI RMF 1.0 (Jan 2023), EU AI Act in force (Aug 1 2024)
- Care: Legal timelines change: state facts with dates and sources, no advice.
