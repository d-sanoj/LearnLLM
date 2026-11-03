# LearnLLM

A learn-in-public course in **AI engineering**: how to design, build, test, secure and ship software that uses large language models.

One concept a day. Every lesson is a small folder with a written lesson, runnable code and tests, and every module pins its dependencies to what existed when the module was written.

## Start here

- [`course/README.md`](course/README.md) is the syllabus and progress index (24 modules, 243 lessons).
- [`course/GLOSSARY.md`](course/GLOSSARY.md) defines the terms.
- [`course/23-capstone/`](course/23-capstone/) is the AI Support Platform that ties everything together.
- [`Notebooks/`](Notebooks/) holds the exploratory Jupyter notebooks (Day 1 to Day 5, March 2026).

## Learning path

Foundations (modules 00 to 04): environment, SDLC and planning, Python, code quality, MVC and layered architecture.
LLM engineering (05 to 12): LLM fundamentals, prompts, APIs, FastAPI, embeddings, RAG, agents, evaluation and observability.
Model adaptation (13 to 15): fine-tuning, LoRA and QLoRA, image generation.
Platform engineering (16 to 22): OAuth2/OIDC/JWT, microservices, architecture, system design, delivery, MLOps and LLMOps, security.
Capstone (23): one product built end to end.

## How to run a lesson

```bash
cd course/<module>
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
cd <NN>-<slug>
pytest -q
```

`make verify` (see `scripts/verify_lessons.py`) runs every lesson twice. Lessons run offline: paid APIs and GPUs are replaced by fakes, recordings and tiny models. Docker, Compose and Kubernetes files are validated statically; they are not built or deployed in CI for this repository.

## Notebooks environment

The notebooks use the root `pyproject.toml` / `uv.lock` environment (Python 3.12).
