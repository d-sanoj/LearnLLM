# LearnLLM

A learn-in-public course in **AI engineering**: how to design, build, test, secure and ship software that uses large language models.

One concept at a time. Every lesson is a small folder with a written lesson, runnable code and tests.

## Start here

- [`course/README.md`](course/README.md) is the syllabus and progress index.
- [`course/GLOSSARY.md`](course/GLOSSARY.md) defines the terms as they appear.
- Each lesson lives in `course/<module>/<NN>-<slug>/` and contains `README.md`, code and tests.
- [`Notebooks/`](Notebooks/) holds the exploratory Jupyter notebooks (Day 1 to Day 5, March 2026): API basics, tokenizing, other clients, prompt caching, Gradio and a simple chatbot.

## How to run a lesson

```bash
cd course/<module>
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
cd <NN>-<slug>
pytest -q
```

Lessons run offline. Anything that would need a paid API or a GPU uses a fake, a recording or a tiny model.

## Notebooks environment

The notebooks use the root `pyproject.toml` / `uv.lock` environment (Python 3.12). The course modules each have their own pinned `requirements.txt`.
