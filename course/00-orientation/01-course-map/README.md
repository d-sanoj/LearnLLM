# How this course works

Module 00 · Orientation & Dev Environment · lesson 1 of 5

**Goal.** Syllabus, lesson format, glossary seed and the progress index that later days extend.

## What this course is

A practical path from "I can call an LLM API" to "I can design, build, test, secure and operate an AI service". It is organised in **modules**; each module has **lessons**; each lesson teaches exactly one concept with a written explanation, code you can run, and tests that prove the code does what the lesson says.

## How a lesson is laid out

```text
course/05-llm-fundamentals/03-embeddings-intro/
├── README.md        the lesson
├── word_vectors.py  runnable code
└── test_word_vectors.py
```

Every lesson README follows the same template: goal, concept, an enterprise-style example, how to run it, how to test it, exercises, and an "existed since" note listing what the lesson depends on and when it became publicly available.

## Rules of the course

1. **One concept per lesson.** Small enough to finish in one sitting.
2. **Offline by default.** No lesson needs an API key or a GPU. Real providers are opt-in through environment variables.
3. **Pinned dependencies.** Each module has a `requirements.in` (what we use directly) and a `requirements.txt` (the full lock, resolved as of the module's first day).
4. **Links go backwards.** A lesson only refers to earlier lessons.
5. **Tests are part of the lesson.** If a claim matters, a test checks it.

## Exercises

- Read the module list in `course/README.md` and note which modules you already know.
- Pick one lesson and find its "existed since" section; check one of the dates yourself.

## Run it

```bash
cd course/00-orientation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-course-map
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Git (2005), Markdown (2004)
