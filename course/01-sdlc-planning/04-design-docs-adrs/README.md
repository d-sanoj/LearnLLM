# Design docs and ADRs

Module 01 · SDLC & Planning Fundamentals · lesson 4 of 6

**Goal.** Design-doc template and a CLI that creates numbered Architecture Decision Records.

## Write down the why

Code shows *what* the system does. It rarely shows *why* it was built that way. A **design document** captures the problem, the options considered and the chosen approach before the work is expensive to change. An **Architecture Decision Record (ADR)** is the smallest useful unit of that: one short file per significant decision.

Michael Nygard proposed ADRs in a November 2011 article, "Documenting Architecture Decisions". The format is intentionally small:

- **Title**: a short noun phrase, numbered.
- **Status**: proposed, accepted, deprecated or superseded by another ADR.
- **Context**: the forces at play.
- **Decision**: what we will do, in full sentences.
- **Consequences**: what becomes easier and harder.

Records are never edited to rewrite history; a new ADR supersedes an old one.

## Code

`adr_new.py` creates the next numbered ADR file from `adr_template.md`: it scans a directory for `NNNN-*.md`, picks the next number, slugifies the title and writes the file. `adr/0001-record-architecture-decisions.md` is the first record of the course repository: the decision to use ADRs.

```bash
python adr_new.py "Use SQLite for local development" --dir adr
```

## Design doc outline

Context and goals, non-goals, proposed design, alternatives considered, risks, open questions. One to three pages is plenty.

## Exercises

1. Write an ADR for "Fake LLM adapters in tests" using the script.
2. Add a `--status` option.

## Run it

```bash
cd course/01-sdlc-planning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-design-docs-adrs
python adr_new.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- ADRs (Nygard, Nov 2011)
