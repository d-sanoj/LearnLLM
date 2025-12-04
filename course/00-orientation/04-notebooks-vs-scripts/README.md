# Notebooks vs scripts vs packages

Module 00 · Orientation & Dev Environment · lesson 4 of 5

**Goal.** When to use each; convert a notebook to a tested module with nbformat-free JSON parsing.

## Three homes for code

| Form | Best for | Weak at |
| --- | --- | --- |
| **Notebook** (`.ipynb`) | Exploring data, plotting, teaching, quick experiments | Reuse, testing, code review diffs |
| **Script** (`.py` run directly) | One-off jobs, command-line tools | Sharing logic between jobs |
| **Package / module** (importable `.py` with tests) | Anything that will run twice | Fast exploration |

A healthy AI project moves code **left to right**: explore in a notebook, then lift the parts that work into a module with tests, and keep the notebook as a thin demo that imports the module.

## What is inside a notebook file

An `.ipynb` file is JSON: a list of cells, each with a `cell_type` (`markdown` or `code`) and a `source` (a list of lines). Because it is plain JSON you can read it with the standard library, no Jupyter needed.

`notebook_to_script.py` reads a notebook and writes the code cells to a script, turning markdown cells into comments and skipping IPython magics (lines starting with `%` or `!`). That is the first step of "lifting" notebook code into a module.

```bash
python notebook_to_script.py demo.ipynb > demo_script.py
```

## Enterprise habits

- Strip notebook outputs before committing (they bloat diffs and can leak data).
- Put reusable code in a package and import it from the notebook.
- Test the module, not the notebook.

## Exercises

1. Add a flag that keeps markdown as `# %% [markdown]` cell markers.
2. Make the converter fail loudly when a notebook has no code cells.

## Run it

```bash
cd course/00-orientation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-notebooks-vs-scripts
python notebook_to_script.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Project Jupyter (2014)
