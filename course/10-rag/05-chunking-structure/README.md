# Chunking II: recursive and structure-aware

Module 10 · Retrieval-Augmented Generation · lesson 5 of 17

**Goal.** Recursive splitter, Markdown-header splitter and simple semantic splitting.

## Respecting document structure

Fixed windows cut mid-sentence and mix unrelated sections. Two better strategies:

**Recursive splitting** tries separators from coarse to fine (`"\n\n"`, `"\n"`, `". "`, `" "`, then characters). A piece that fits is kept; one that does not is split with the next separator. Small neighbours are then merged back up to the size limit. The result follows paragraphs and sentences whenever possible.

**Structure-aware splitting** uses the format itself. For Markdown, split on headings and store the heading path (`Leave policy > Sick leave`) as metadata, and optionally prefix it to the chunk text so the embedding knows the topic.

**Semantic splitting** embeds consecutive sentences and starts a new chunk where similarity between neighbours drops below a threshold. It costs one embedding per sentence at ingestion time.

There is no universally best splitter; compare them with retrieval metrics on your documents.

## Code

`chunk_recursive.py` implements `recursive_split`, `markdown_sections` (heading-path metadata) and `semantic_split` (with any sentence embedder; tests use a topic-word embedder). Tests check size limits, that paragraph boundaries are preferred, heading paths, and that a topic change starts a new semantic chunk.

## Exercises

1. Add code-block awareness: never split inside a fenced block.
2. Compare the three splitters on the policy documents with lesson 14's metrics.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-chunking-structure
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Recursive text splitters (LangChain, Oct 2022)
