# Loading and parsing documents

Module 10 · Retrieval-Augmented Generation · lesson 2 of 17

**Goal.** Text, Markdown, HTML and PDF loaders producing a common Document model.

## Getting text out of files

Retrieval quality is capped by parsing quality. Every loader should return the same shape so the rest of the pipeline does not care about formats:

```python
Document(text=..., metadata={"source": "handbook.pdf", "page": 3, "format": "pdf"})
```

Format notes:

| Format | Tooling | Pitfalls |
|---|---|---|
| Plain text / Markdown | `Path.read_text` | Encodings; keep headings for structure-aware chunking |
| HTML | stdlib `html.parser` (or BeautifulSoup) | Scripts, styles and navigation boilerplate |
| PDF | `pypdf` | Reading order, columns, headers and footers, scanned images (need OCR) |

Keep one `Document` per **page** for PDFs so citations can point to a page. Pin the PDF library version: text extraction output changes between releases.

## Code

`loaders.py` provides `load_text`, `load_html` (drops `script`, `style` and `nav`) and `load_pdf`, plus a `load_any` dispatcher by file extension. `sample.pdf` (two pages) and `sample.html` are fixtures. Tests check page metadata, boilerplate removal and the dispatcher's error on unknown formats.

## Exercises

1. Add a DOCX loader behind the same interface.
2. Detect pages with no extractable text (likely scans) and flag them for OCR.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-document-loading
python loaders.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- pypdf (2014), BeautifulSoup (2004)
- Care: PDF parsing libraries change majors: pin by day.
