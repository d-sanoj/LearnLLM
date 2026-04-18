# Cleaning and metadata

Module 10 · Retrieval-Augmented Generation · lesson 3 of 17

**Goal.** Whitespace and boilerplate removal; metadata for source, section, date and ACL.

## Clean text, rich metadata

Raw extracted text carries noise that hurts both embeddings and prompts: repeated headers and footers, page numbers, hyphenated line breaks, runs of whitespace, invisible characters. Clean it **before** chunking, and keep the cleaning deterministic so re-ingestion produces identical chunks (and identical hashes, next lessons).

Metadata is what turns a bag of chunks into a usable knowledge base:

| Field | Used for |
|---|---|
| `source`, `page`, `section` | Citations |
| `updated` (ISO date) | Freshness filters, tie-breaking |
| `acl` (groups allowed) | Filtering *before* retrieval so users never see restricted text |
| `doc_type`, `lang` | Routing and filters |

Access control must be enforced by the retriever's filter, never by asking the model to ignore something.

## Code

`clean.py` provides `normalize_text` (Unicode NFKC, de-hyphenation, whitespace), `strip_repeated_lines` (drops lines that repeat across most pages, such as headers) and `extract_metadata`, which reads front matter-style `key: value` lines. `allowed` checks an ACL against a user's groups. Tests cover each.

## Exercises

1. Remove lines that are only a page number ("Page 3 of 10").
2. Add a `checksum` metadata field and explain how it helps ingestion.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-cleaning-metadata
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Data-cleaning practice
